// Plays an LCD-like write bus on the XIAO's own pins and captures it with the parallel input (PARLIO),
// clocked by the write strobe. No wiring: each pin is output and input at once.
// These pins are driven: run it on a bare XIAO only.

#include <Arduino.h>
#include <Debug.h>
#include <driver/gpio.h>
#include <driver/parlio_rx.h>
#include <esp_cpu.h>
#include <esp_heap_caps.h>
#include <soc/gpio_reg.h>

// D0..D7 then A0 (command/data), then the write strobe. Same pins as planned for the board.
static const gpio_num_t DATA_PINS[9] = {
  GPIO_NUM_0, GPIO_NUM_1, GPIO_NUM_2, GPIO_NUM_21, GPIO_NUM_22, GPIO_NUM_23, GPIO_NUM_16, GPIO_NUM_17,
  GPIO_NUM_19
};
static const gpio_num_t PIN_WR = GPIO_NUM_20;

static const size_t RING_SAMPLES = 1024;
static const size_t RING_BYTES = RING_SAMPLES * 2;

struct Timing { uint32_t low_ns, period_ns; };
static const Timing TIMINGS[] = {{1000, 4000}, {500, 2000}, {250, 1000}, {125, 1000}, {60, 1000}};

static parlio_rx_unit_handle_t rx;
static parlio_rx_delimiter_handle_t delimiter;
static uint16_t *ring;
static uint32_t dataMask;

static volatile uint32_t received, errors, errorsSwapped, firstError;

// Pseudo-random 9-bit value for write number n, so a lost or repeated write shows up at once
static inline uint16_t IRAM_ATTR expected(uint32_t n) {
  uint32_t x = (n + 1) * 2654435761u;
  return (x >> 15) & 0x1FF;
}

static bool IRAM_ATTR onPartial(parlio_rx_unit_handle_t, const parlio_rx_event_data_t *e, void *) {
  const uint16_t *s = (const uint16_t *)e->data;
  uint32_t n = received;
  for (size_t i = 0; i < e->recv_bytes / 2; i++, n++) {
    uint16_t want = expected(n);
    if ((s[i] & 0x1FF) != want) {
      if (errors == 0) firstError = n;
      errors = errors + 1;
    }
    if ((__builtin_bswap16(s[i]) & 0x1FF) != want) errorsSwapped = errorsSwapped + 1;
  }
  received = n;
  return false;
}

static inline void IRAM_ATTR waitUntil(uint32_t start, uint32_t cycles) {
  while (esp_cpu_get_cycle_count() - start < cycles) {}
}

static void IRAM_ATTR writeBus(uint16_t value, uint32_t lowCycles, uint32_t periodCycles) {
  uint32_t set = 0;
  for (int b = 0; b < 9; b++) if (value & (1 << b)) set |= 1u << DATA_PINS[b];

  noInterrupts();
  uint32_t t = esp_cpu_get_cycle_count();
  REG_WRITE(GPIO_OUT_W1TC_REG, (dataMask & ~set) | (1u << PIN_WR));
  REG_WRITE(GPIO_OUT_W1TS_REG, set);
  waitUntil(t, lowCycles);
  REG_WRITE(GPIO_OUT_W1TS_REG, 1u << PIN_WR);  // the LCD latches on this edge
  interrupts();
  waitUntil(t, periodCycles);
}

static void startCapture() {
  parlio_rx_unit_config_t cfg = {};
  cfg.trans_queue_depth = 4;
  cfg.max_recv_size = RING_BYTES;
  cfg.data_width = 16;
  cfg.clk_src = PARLIO_CLK_SRC_EXTERNAL;
  cfg.ext_clk_freq_hz = 1000000;
  cfg.exp_clk_freq_hz = 1000000;
  cfg.clk_in_gpio_num = PIN_WR;
  cfg.clk_out_gpio_num = GPIO_NUM_NC;
  cfg.valid_gpio_num = GPIO_NUM_NC;
  for (int i = 0; i < 16; i++) cfg.data_gpio_nums[i] = i < 9 ? DATA_PINS[i] : GPIO_NUM_NC;
  cfg.flags.free_clk = 0;  // the strobe only moves when the LCD is written
  ESP_ERROR_CHECK(parlio_new_rx_unit(&cfg, &rx));

  parlio_rx_soft_delimiter_config_t del = {};
  del.sample_edge = PARLIO_SAMPLE_EDGE_POS;
  del.bit_pack_order = PARLIO_BIT_PACK_ORDER_LSB;
  del.eof_data_len = RING_BYTES;
  ESP_ERROR_CHECK(parlio_new_rx_soft_delimiter(&del, &delimiter));

  parlio_rx_event_callbacks_t cbs = {};
  cbs.on_partial_receive = onPartial;
  ESP_ERROR_CHECK(parlio_rx_unit_register_event_callbacks(rx, &cbs, nullptr));

  // After the driver has claimed the pins as inputs, also drive them
  for (gpio_num_t p : DATA_PINS) gpio_set_direction(p, GPIO_MODE_INPUT_OUTPUT);
  gpio_set_level(PIN_WR, 1);
  gpio_set_direction(PIN_WR, GPIO_MODE_INPUT_OUTPUT);
  ESP_ERROR_CHECK(parlio_rx_unit_enable(rx, true));
}

static void runTest(const Timing &t) {
  received = 0;
  errors = 0;
  errorsSwapped = 0;
  firstError = 0;
  memset(ring, 0xFF, RING_BYTES);

  parlio_receive_config_t rc = {};
  rc.delimiter = delimiter;
  rc.flags.partial_rx_en = 1;
  ESP_ERROR_CHECK(parlio_rx_unit_receive(rx, ring, RING_BYTES, &rc));
  ESP_ERROR_CHECK(parlio_rx_soft_delimiter_start_stop(rx, delimiter, true));

  const uint32_t mhz = getCpuFrequencyMhz();
  const uint32_t low = t.low_ns * mhz / 1000, period = t.period_ns * mhz / 1000;
  uint32_t sent = 0;
  // Screen refreshes of varying size, separated by pauses during which the strobe is still
  for (int burst = 0; burst < 200; burst++) {
    int count = 100 + (burst * 37) % 900;
    for (int i = 0; i < count; i++) writeBus(expected(sent++), low, period);
    delay(1 + burst % 7);
  }
  delay(20);

  // The last writes raise no interrupt until the DMA block is full: are they already in memory?
  uint32_t inMemory = received;
  while (inMemory < sent && (ring[inMemory % RING_SAMPLES] & 0x1FF) == expected(inMemory)) inMemory++;

  DEBUG_PRINTLN("WR low %4lu ns, period %4lu ns: sent %lu, by interrupt %lu, in memory %lu, errors %lu (bytes swapped: %lu), first at %lu -> %s",
    t.low_ns, t.period_ns, sent, received, inMemory, errors, errorsSwapped, firstError,
    received > 0 && errors == 0 && sent - received <= RING_SAMPLES ? "OK" : "FAIL");
  DEBUG_PRINTLN("  first raw %04x %04x %04x %04x, expected %04x %04x %04x %04x",
    ring[0], ring[1], ring[2], ring[3],
    expected(sent / RING_SAMPLES * RING_SAMPLES), expected(sent / RING_SAMPLES * RING_SAMPLES + 1),
    expected(sent / RING_SAMPLES * RING_SAMPLES + 2), expected(sent / RING_SAMPLES * RING_SAMPLES + 3));

  parlio_rx_soft_delimiter_start_stop(rx, delimiter, false);
  parlio_rx_unit_disable(rx);
  parlio_rx_unit_enable(rx, true);
}

void setup() {
  DEBUG_INIT();
  for (gpio_num_t p : DATA_PINS) dataMask |= 1u << p;
  ring = (uint16_t *)heap_caps_aligned_calloc(4, 1, RING_BYTES, MALLOC_CAP_DMA | MALLOC_CAP_INTERNAL);
  startCapture();
}

void loop() {
  DEBUG_PRINTLN("--- LCD capture test ---");
  for (const Timing &t : TIMINGS) runTest(t);
  delay(5000);
}
