// Streaming 48 kHz LTC, 23.976 or 24 NDF. Input is one signed 16-bit channel.
// Track the frame number and first edge of each valid frame.
#include <stdint.h>
#define DAY (24u * 60 * 60 * 24)
static inline int level(int sample) {
  return sample > 300 ? 1 : sample < -300 ? -1 : 0;
}

typedef struct {
  uint32_t sample, last_edge, window, last_start, last_frame;
  uint32_t edges[80];
  uint64_t data;
  uint16_t sync;
  int polarity, half, count, cursor, streak;
  uint32_t history[12];
} Reader;
static int digit(uint64_t data, int shift, unsigned mask) {
  int units = (data >> shift) & 15;
  return units > 9 ? 100 : units + 10 * ((data >> (shift + 8)) & mask);
}
static void ltc_sample(Reader *r, int16_t s, uint32_t samples) {
  uint32_t now = r->sample++;
  int sign = level(s);
  if (!sign || sign == r->polarity) {
    if (now - r->last_edge > 30) r->count = r->half = r->streak = 0;
    return;
  }
  uint32_t duration = now - r->last_edge;
  r->last_edge = now;
  r->polarity = sign;
  if (duration < 8 || duration > 30 || (r->half && duration >= 19)) {
    r->count = r->half = r->streak = 0;
    return;
  }
  if (!r->half) r->edges[r->cursor] = now - duration;
  if (duration < 19 && !r->half) {
    r->half = 1;
    return;
  }
  r->data = (r->data >> 1) | ((uint64_t)(r->sync & 1) << 63);
  r->sync = (r->sync >> 1) | (r->half << 15);
  r->half = 0;
  if (++r->cursor == 80) r->cursor = 0;
  if (r->count < 80) r->count++;
  if (r->count != 80 || r->sync != 0xbffc || (r->data & 0x400)) return;
  int h = digit(r->data, 48, 3), m = digit(r->data, 32, 7);
  int sec = digit(r->data, 16, 7), f = digit(r->data, 0, 3);
  if (h >= 24 || m >= 60 || sec >= 60 || f >= 24) return;
  uint32_t frame = ((h * 60 + m) * 60 + sec) * 24 + f;
  uint32_t start = r->edges[r->cursor], step = start - r->last_start;
  if (now - start < 1995 || now - start > 2009) return;
  if (frame != (r->last_frame + 1) % DAY || step < 1995 || step > 2009) r->streak = 0;
  r->last_start = start;
  r->last_frame = frame;
  // A bounded span distinguishes 24 from 23.976 without accumulating clock skew.
  r->history[r->window] = start;
  if (++r->window == 12) r->window = 0;
  if (r->streak < 12) r->streak++;
  if (r->streak == 12) {
    uint32_t span = start - r->history[r->window];
    if (span < 11 * samples - 6 || span > 11 * samples + 6) r->streak = 0;
  }
}

typedef uint64_t U;
typedef uint32_t W;
#define R(a) (*(volatile W *)(U)(a))
#define Q(a) (*(volatile U *)(U)(a))
#define B(a) (*(volatile uint8_t *)(U)(a))
// Same native byte as 1.3.1 REC_FLAG_CHG (core offset 0x8c18).
#define REC_FLAG B(0x1165528ee)
#define AUDIO_OWNER Q(0x1162f7188)
#define MONITOR 0x11c780c30UL
#define REC_A 0x11f110ce0UL
#define REC_B 0x11f11a150UL
#define LIVE 0x116af3e10UL
#define PRE 0x116af3d28UL
#define PA 0x42297f000UL
#define VA 0x12297f000UL
#define CUR Q(0x116338480)
#define PAGE 8192
#define SIZE (12 * PAGE)
#define FIRST 0x11f118564UL
#define SECOND 0x11f11b008UL
#define STOCK (R(FIRST) == 0x9757f11f && R(SECOND) == 0x9757e676)
extern int install(void);
extern void audio(void);
static int owned(U site) {
  U target = (U)audio;
  return R(site) == (0x94000000u | (((target - site) >> 2) & 0x3ffffff));
}
static int hooks_owned(void) { return owned(FIRST) && owned(SECOND); }
enum { STOCK_HOOKS, INSTALLED, FAILED };

enum { STARTING, ROUTING, RECHECK };
struct State {
  _Atomic W armed;
  W hooks, verified, routed, rejected, target;
  U next;
  W last, seen, stagnant;
  int vote;
  W count;
  _Atomic W recording;
  Reader r;
  volatile W silent_pages, uniform, partial;
  // Cumulative RAM counters survive stop. No logging calls in the recorder.
  volatile W expired, layout, changed, signal;
  int last_shift;
  W after_rec, pending;
  // Only the recorder thread updates this decoder.
  Reader recovery;
  U expected;
  W samples;
};
_Static_assert(__builtin_offsetof(struct State, armed) == 0, "shutdown ABI");
struct State state __attribute__((section(".data"))) = {0};
// Same FREE RUN / 23.976 or 24 NDF / 48 kHz stereo constraints for every
// format-9 quality in the 59.94 Hz and 24 Hz lists.
// The pinned core sets x28 to its own base + 0x18000 at 0x043c.
// Read its live flags directly without publishing a UI pointer across tasks.
extern volatile W quality_mask;
static int enabled(void) {
  return (quality_mask & 0x101) == 0x101;
}
static W frame_samples(void) {
  if (!enabled() || B(0x116527e42) != 9) return 0;
  W qid = *(volatile uint16_t *)0x11652892aUL;
  switch (qid) {
#include "quality.inc"
  default:
    return 0;
  }
}
static int profile(void) {
  return state.samples && frame_samples() == state.samples && !B(0x11652999a) && R(0x10fa6d1e0) == 1 &&
         B(0x10fa6d1e4) == 24 && R(0x10fa6d1e8) == 1 && Q(0x11775b228) == 0x200000000 &&
         Q(0x11775b230) == 0x400000000 && Q(0x11775b238) == 0x100000000;
}
static int monitor(void) {
  return profile() && AUDIO_OWNER == MONITOR && Q(0x117b24400) == 0x11c745220 &&
         Q(0x1163384f0) == PA && R(0x1163384d8) == SIZE && R(0x116338570) == PAGE;
}
static int idle(void) {
  if (REC_FLAG) return 0;
  U reg = Q(0x12161e290);
  return reg >= 0x110000000 && reg <= 0x11fffffd8 && !(reg & 7) && Q(reg + 24) == reg + 16 &&
         Q(reg + 32) == reg + 16 && !Q(0x121606810) && !R(0x12169305c);
}
static W frames(W x) {
  W h = x & 255, m = (x >> 8) & 255, s = (x >> 16) & 255, f = x >> 24;
  return h < 24 && m < 60 && s < 60 && f < 24 ? ((h * 60 + m) * 60 + s) * 24 + f : DAY;
}
static W pack(W f) {
  f %= DAY;
  return f / 86400 | (f / 1440 % 60) << 8 | (f / 24 % 60) << 16 | (f % 24) << 24;
}
static void clear_reader(Reader *r) {
  for (unsigned i = 0; i < sizeof(*r); i++)
    ((volatile unsigned char *)r)[i] = 0;
}
static int locked(const Reader *r) {
  W age = r->sample - r->last_start;
  return r->streak == 12 && age >= 1995 && age <= 4010;
}
static void reset(void) {
  state.armed = state.pending = 0;
  state.silent_pages = state.uniform = state.partial = 0;
  state.next = 0;
  state.count = state.seen = state.stagnant = 0;
  clear_reader(&state.r);
}
// A missing monitor page is not a negative LTC decode. Bound a previously
// verified lock by both FREE RUN and poll count until the first submission.
static int recent(W limit) {
  W now = frames(R(LIVE)), last = frames(state.last);
  return state.verified && (state.armed || state.pending) && now < DAY && last < DAY &&
         (now + DAY - last) % DAY <= limit;
}
// The first observed REC callback was 30 frames past the last monitor page.
static void gap(int starting) {
  if (!recent(36) || ++state.stagnant > 200) {
    reset();
    return;
  }
  // REC_FLAG is sampled. A late edge may confirm a stopped monitor after
  // the idle deadline. Keep the original deadline and never extend it.
  if (!starting && (!recent(4) || state.stagnant > 20)) {
    state.armed = 0;
    state.pending = 1;
  } else if (state.pending && REC_FLAG == 1) {
    state.pending = 0;
    state.armed = 1;
  }
}
static inline void invalidate_page(U start, W length) {
  for (U a = start; a < start + length; a += 64)
    __asm__ volatile("dc ivac,%0" ::"r"(a) : "memory");
  __asm__ volatile("dsb sy" ::: "memory");
}
static void poll(void) {
  struct State *s = &state;
  if (s->hooks == FAILED) return;
  W samples = frame_samples();
  if (samples && samples != s->samples) {
    reset();
    s->verified = 0;
    s->samples = samples;
  }
  if (!profile()) {
    if (s->next || s->armed || s->pending) reset();
    return;
  }
  // REC can temporarily unregister the monitor callback. Preserve the
  // prior lock across the handoff, never poll idle PCM or jam during REC.
  U cb = AUDIO_OWNER;
  if (cb == REC_A || cb == REC_B) {
    s->after_rec = 1;
    if (!s->recording) gap(1);
    return;
  }
  // The native REC flag can precede the recorder callback while the
  // monitor stalls or unregisters. Hold only an existing, unexpired lock.
  if ((cb == 0 || cb == MONITOR) && REC_FLAG == 1) {
    if (!s->recording) gap(1);
    return;
  }
  if (s->recording || s->silent_pages) {
    s->recording = 0;
    reset();
  }
  // An idle check can briefly fail before recorder ownership is established.
  // Only a real submission marks a take. Never poll PCM while busy.
  if (cb != 0 && cb != MONITOR) {
    reset();
    return;
  }
  int busy = !idle();
  if (!cb || busy) {
    gap(busy);
    return;
  }
  if (!monitor()) {
    reset();
    return;
  }
  U end = CUR;
  if (end < PA || end >= PA + SIZE || (end - PA) % PAGE) {
    reset();
    return;
  }
  if (!s->next) {
    s->next = end;
    s->last = R(LIVE);
    return;
  }
  if (s->pending && s->next != end) {
    reset();
    return;
  }
  if (s->next == end) {
    if (s->armed || s->pending)
      gap(0);
    else if (++s->stagnant > 5)
      reset();
    return;
  }
  // Twelve pages in the ring. Drain at most four completed pages and
  // leave ample separation from DMA. A whole lap is over six video ticks.
  W pages = ((end + SIZE - s->next) % SIZE) / PAGE;
  W live = R(LIVE), now = frames(live), prev = frames(s->last);
  if (pages > 4 || now == DAY || prev == DAY ||
      (now + DAY - prev) % DAY > (pages + 2) / 2) {
    reset();
    return;
  }
  s->stagnant = 0;
  Reader *r = &s->r;
  for (W page = 0; page < pages; page++) {
    volatile int32_t *p = (void *)(VA + (s->next - PA));
    invalidate_page((U)p, PAGE);
    for (W i = 0; i < PAGE / 8; i++)
      ltc_sample(r, p[2 * i + 1] >> 16, samples);
    s->next = PA + (s->next - PA + PAGE) % SIZE;
    U cursor = CUR;
    if (cursor < PA || cursor >= PA + SIZE || (cursor - PA) % PAGE ||
        (cursor + SIZE - end) % SIZE > PAGE) {
      reset();
      return;
    }
    if (!monitor() || !idle()) {
      U owner = AUDIO_OWNER;
      if (profile() && (owner == REC_A || owner == REC_B || owner == 0 ||
                        (owner == MONITOR && REC_FLAG)))
        gap(1);
      else
        reset();
      return;
    }
  }
  W finished = frames(R(LIVE));
  if (finished == DAY || (finished + DAY - now) % DAY > 1) {
    reset();
    return;
  }
  s->last = live;
  s->seen += now != prev;
  if (!locked(r)) {
    s->armed = 0;
    s->count = 0;
    return;
  }
  if (s->hooks == INSTALLED && !hooks_owned()) {
    reset();
    return;
  }
  // After the initial verified jam the waveform controls audio. An
  // uncertain clock observation must not discard a continuous LTC stream.
  if (s->verified && !s->armed) s->armed = 1;
  if (CUR != end || R(LIVE) != live) return;
  W age = r->sample - r->last_start;
  // Average the phase error over multiple video ticks.
  int diff = (int)((r->last_frame + DAY - now) % DAY);
  if (diff >= (int)DAY / 2) diff -= (int)DAY;
  int period = (int)samples;
  int err = diff * period + (int)age - period / 2 + 192;
  if (s->count && (err - s->vote > 2200 || err - s->vote < -2200))
    s->count = 0;
  // Maintain a bounded running mean so a large clock offset cannot overflow.
  if (!s->count)
    s->vote = err;
  else
    s->vote += (err - s->vote) / (int)(s->count + 1);
  if (++s->count < 32 || s->seen < 20) return;
  int shift = (s->vote + (s->vote < 0 ? -period : period) / 2) / period;
  s->last_shift = shift;
  // Only a recorder-to-monitor transition permits another correction.
  // A decoder dropout alone must never trigger repeated clock writes.
  int aligned = shift >= -1 && shift <= 1;
  if (s->verified && (!s->after_rec || aligned)) {
    s->after_rec = 0;
    s->count = 16;
    return;
  }
  W pre = R(PRE);
  // A previous 30-count mode may leave frames 24..29 in the preset.
  // Match the camera's 24-count display, never clamp LIVE or invalid HMS.
  W f = pre >> 24;
  W preset = frames(f >= 24 && f < 30 ? (pre & 0xffffff) | (23u << 24) : pre);
  if (preset == DAY || !monitor() || !idle() || CUR != end || R(LIVE) != live || R(PRE) != pre)
    return;
  if (s->hooks == STOCK_HOOKS) {
    if (!STOCK) return;
    s->hooks = FAILED;
    if (install()) return;
    s->hooks = INSTALLED;
  }
  // Installation can span a tick. Discard stale observations without
  // reinstalling either branch or writing a stale clock.
  if (!idle() || !monitor() || CUR != end || R(LIVE) != live || R(PRE) != pre ||
      !hooks_owned()) {
    reset();
    return;
  }
  s->armed = s->verified = s->after_rec = 0;
  s->target = pack(now + DAY + shift);
  W target_pre = shift ? pack(preset + DAY + shift) : pre;
  s->hooks = FAILED; // A partial clock write must never be retried.
  if (shift) {
    R(LIVE) = s->target;
    if (R(LIVE) != s->target) return;
    R(PRE) = target_pre;
  }
  if (R(LIVE) == s->target && R(PRE) == target_pre) {
    s->hooks = INSTALLED;
    s->vote -= shift * period;
    s->last = s->target;
    s->verified = s->armed = 1;
  }
}
__attribute__((section(".tick"))) int tick(void) {
  poll();
  return 8;
}

// Short handoffs can contain less than a whole LTC frame. Require a current
// idle lock AND a biphase waveform on this block. Never key off volume alone.
// First try the full page. After a glitch require tighter edge spacing
// and 350 consecutive samples of mixed biphase transitions.
static int carrier(volatile W *p, W pairs, W recover) {
  W first = 0, last = 0, transitions = 0, shorts = 0, longs = 0, half = 0;
  int polarity = 0;
  for (W i = 0; i < pairs; i++) {
    int x = (int32_t)p[2 * i + 1] >> 16;
    int sign = level(x);
    W d = i - last;
    if (!recover && d > 30) return 0;
    if (!sign || sign == polarity) continue;
    if (!polarity || (!recover && !transitions)) {
      first = i; // first observed level need not start on an edge
    } else if (d >= 8 + recover && d <= 17 - recover) {
      shorts++;
      half ^= 1;
    } else if (d >= 21 + recover && d <= 29 - recover && (!half || !longs)) {
      longs++;
      half = 0;
    } else {
      if (!recover) return 0;
      first = i;
      shorts = longs = half = 0;
    }
    last = i;
    transitions += polarity != 0;
    polarity = sign;
    if (recover && i - first >= 350 && longs >= 2 && shorts >= 2) return 1;
  }
  return !recover && longs && shorts && transitions >= 16;
}

// Long zero runs around midnight can span one page without a short
// edge. The sync word prevents a second such page. Never acquire on this.
static int zero_run(volatile W *p, W pairs) {
  W last = 0, first = 0, edges = 0;
  int polarity = 0;
  for (W i = 0; i < pairs; i++) {
    int x = (int32_t)p[2 * i + 1] >> 16;
    int sign = level(x);
    if (i - last > 29) return 0;
    if (!sign || sign == polarity) continue;
    if (!polarity) {
      polarity = sign;
      continue;
    }
    if (!edges)
      first = i;
    else {
      int drift = (int)(i - first) - (int)(edges * 25);
      if (i - last < 22 || drift < -2 || drift > 3) return 0;
    }
    edges++;
    last = i;
    polarity = sign;
  }
  return edges >= 40;
}
static int classify(volatile W *p, W pairs, int allow_zero) {
  if (carrier(p, pairs, 0)) return 1;
  if (carrier(p, pairs, 1)) return 2;
  return allow_zero && zero_run(p, pairs) ? 3 : 0;
}

// 0210 recorder setup (11F0EF290) allocates a type-7 block at each start.
// Validate its tagged handle like 11CC6C500 before touching any DMA page.
#define ALLOCATION Q(0x121680318)
#define BLOCK 0xe00000UL
static int allocation(U handle, U output) {
  U desc = (handle & 0x00ffffffffffffffUL) | Q(0x116ad6db0);
  U offset = desc - 0x11259a488UL;
  if (!handle || !R(0x116ac5c1c) || offset >= 1000 * 648 || offset % 648 ||
      !R(0x116ad6dc0UL + 4 * (offset / 648)) || B(desc + 0x25) != handle >> 56 ||
      R(desc + 0x20) != 7)
    return 0;
  U base = Q(desc + 8), size = Q(desc + 16);
  W pad = R(desc + 0x28);
  if ((pad && pad != 512) || (base & 511) || base < 0x400000000UL ||
      base >= 0x600000000UL || size > 0x600000000UL - base)
    return 0;
  // If the first request crosses a 64 MiB boundary, the firmware retries
  // with twice the space and places the rings in the second half.
  if (size == BLOCK + pad)
    return output == base && (base >> 26) == ((base + BLOCK) >> 26);
  return size == 2 * BLOCK + pad && output == base + BLOCK;
}
#define SPACING 0x180000UL
#define INPUT_SIZE 0x18000
#define OUTPUT_SIZE 0x80000
static int within(U p, U base, W capacity, W n) {
  return n <= capacity && p >= base && p <= base + capacity - n && !((p - base) % PAGE);
}
static int recorder(U completion) {
  U owner = AUDIO_OWNER;
  if (owner == REC_A && completion == 0x11f10f870) return 1;
  if (owner == REC_B && completion == 0x11f11a1f0) return 2;
  return 0;
}
static int valid(U src, U dst, W n, U completion, U input, U handle) {
  if (!state.armed)
    return 0;
  U output = input - SPACING;
  int path = recorder(completion);
  return path && profile() && hooks_owned() && n == PAGE &&
         R(path == 1 ? 0x1216893a0 : 0x12168ecbc) == n && Q(0x12167e9d0) == input &&
         Q(0x12167e9d8) == output && R(0x12167e9b0) == INPUT_SIZE &&
         R(0x12167e9b4) == OUTPUT_SIZE && src == Q(0x12167e950) && dst == Q(0x12167e988) &&
         within(src, input, INPUT_SIZE, n) && within(dst, output, OUTPUT_SIZE, n) &&
         allocation(handle, output) && ALLOCATION == handle;
}
// Allow digital padding only before the first routed page. Twenty pages
// cover ~427 ms at 48 kHz. This never extends the existing lock deadline.
#define MAX_SILENT_PAGES 20
static W zero_prefix(volatile W *p) {
  // Preserve left audio even when only the right input is padded.
  for (W i = 0; i < PAGE / 8; i++)
    if (p[2 * i + 1] != 0) return i;
  return PAGE / 8;
}
// Never acquire from a short carrier pattern alone after loss. Require
// contiguous input pages and the same 12-frame cadence as the monitor.
static int reacquired(volatile W *p, U src, U input) {
  Reader *r = &state.recovery;
  if (src != state.expected) clear_reader(r);
  state.expected = src + PAGE == input + INPUT_SIZE ? input : src + PAGE;
  for (W i = 0; i < PAGE / 8; i++)
    ltc_sample(r, (int32_t)p[2 * i + 1] >> 16, state.samples);
  return locked(r);
}

void route_audio(U src, U dst, W n, U completion) {
  if (state.armed && state.verified && enabled()) {
    if (!state.recording && !recent(36)) {
      state.expired++;
      goto reject;
    }
    U input = Q(0x12167e9d0), handle = ALLOCATION;
    if (!valid(src, dst, n, completion, input, handle)) {
      state.layout++;
      goto recheck;
    }
    volatile W *p = (void *)(src - 0x300000000UL);
    invalidate_page((U)p, n);
    W phase = state.recording;
    W prefix = phase == STARTING ? zero_prefix(p) : 0;
    int confirmed = phase != RECHECK || reacquired(p, src, input);
    int kind = confirmed && prefix < PAGE / 8 ? classify(p, n / 8, phase == ROUTING && !state.uniform) : 0;
    if (!valid(src, dst, n, completion, input, handle)) {
      state.changed++;
      goto recheck;
    }
    if (!confirmed) goto submit;
    if (!kind) {
      // A short suffix cannot prove LTC. Preserve it unmodified and inspect
      // exactly one further page within the original startup budget.
      if (prefix < 640 || state.partial || state.silent_pages >= MAX_SILENT_PAGES) {
        state.signal++;
        goto recheck;
      }
      state.partial = prefix != PAGE / 8;
      state.silent_pages++;
      goto submit;
    }
    for (W i = 0; i < n / 4; i += 2)
      p[i + 1] = p[i];
    for (U a = (U)p; a < (U)p + n; a += 64)
      __asm__ volatile("dc cvac,%0" ::"r"(a) : "memory");
    __asm__ volatile("dsb sy" ::: "memory");
    state.uniform = kind == 3;
    state.recording = ROUTING;
    state.routed++;
  }
  goto submit;
recheck:
  // A transient descriptor mismatch may recover only on a known recorder
  // path. Never read a page with invalid geometry or switch modes mid-take.
  if (!state.armed || !profile() || !hooks_owned() || !recorder(completion))
    goto reject;
  state.expected = 0;
  state.recording = RECHECK;
  state.uniform = 0;
  state.rejected++;
  goto submit;
reject:
  state.armed = 0;
  state.rejected++;
submit: ;
  __attribute__((musttail)) return ((void (*)(U, U, W, U))0x11c7149e0UL)(src, dst, n, completion);
}
