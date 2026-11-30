// ESPHome glue for the station (design 05): reader access, NDEF records, LVGL buttons made at run time.
// Included from filament-selector.yaml (esphome: includes). The logic itself is in station_core.h.
#pragma once

#include <functional>
#include <memory>
#include "esphome/components/json/json_util.h"
#include "esphome/components/nfc/ndef_message.h"
#include "esphome/components/nfc/nfc_tag.h"
#include "esphome/components/pn532/pn532.h"
#include "station_core.h"

namespace station {

// State whose types come from station_core.h. ESPHome places `includes:`
// after the generated globals, so these cannot be `globals:` entries.
struct State {
  Spool cur;                        // the spool on screen
  std::vector<Spool> link_spools;   // Link screen rows
  WriteJob wjob;                    // write, check, retry once (decision 10)
  std::vector<CatalogHint> hints;   // brand weights for the empty-weight editor
};
inline State &st() {
  static State s;
  return s;
}

// The PN532 component keeps the last UID it saw in a protected field and skips that tag until it is
// lifted. A pointer to member taken in a derived class reaches the field without changing ESPHome.
// If a future ESPHome renames current_uid_, this stops compiling (decision 10).
struct PN532Forget : esphome::pn532::PN532 {
  static void forget(esphome::pn532::PN532 *p) { (p->*(&PN532Forget::current_uid_)).clear(); }
};
inline void forget_last_tag(esphome::pn532::PN532 *p) { PN532Forget::forget(p); }

// One NDEF MIME record with the OpenTag3D payload. The reader takes ownership (write_mode).
inline esphome::nfc::NdefMessage *ot3d_message(const std::string &payload) {
  auto *msg = new esphome::nfc::NdefMessage();
  auto rec = std::make_unique<esphome::nfc::NdefRecord>();
  rec->set_tnf(esphome::nfc::TNF_MIME_MEDIA);
  rec->set_type(OT3D_MIME);
  rec->set_payload(payload);
  msg->add_record(std::move(rec));
  return msg;
}

// The OpenTag3D payload on a tag that was just read, empty when there is none.
inline std::string ot3d_record(const esphome::nfc::NfcTag &tag) {
  if (!tag.has_ndef_message()) return "";
  for (const auto &r : tag.get_ndef_message()->get_records())
    if (r->get_type() == OT3D_MIME) return r->get_payload();
  return "";
}

// ---------- Buttons made at run time (Link list, number pad, label chips, catalog hints) ----------
// Each group has one handler, set once at boot from the YAML; the button's index travels in user data.
enum Group { G_LINK = 0, G_PAD = 1, G_LABEL = 2, G_HINT = 3, G_COUNT = 4 };

inline std::function<void(int)> &handler(int group) {
  static std::function<void(int)> h[G_COUNT];
  return h[group];
}

inline void on_click_(lv_event_t *e) {
  intptr_t v = (intptr_t) lv_event_get_user_data(e);
  auto &h = handler((int) (v / 1000));
  if (h) h((int) (v % 1000));
}

inline lv_obj_t *add_button(lv_obj_t *parent, const std::string &text, int x, int y, int w, int h, uint32_t bg,
                            const lv_font_t *font, int group, int index) {
  lv_obj_t *b = lv_button_create(parent);
  lv_obj_set_pos(b, x, y);
  lv_obj_set_size(b, w, h);
  lv_obj_set_style_radius(b, 12, 0);
  lv_obj_set_style_bg_color(b, lv_color_hex(bg), 0);
  lv_obj_set_style_border_width(b, 0, 0);
  lv_obj_set_style_shadow_width(b, 0, 0);
  lv_obj_t *l = lv_label_create(b);
  lv_label_set_text(l, text.c_str());
  lv_label_set_long_mode(l, LV_LABEL_LONG_MODE_DOTS);
  lv_obj_set_width(l, w - 16);
  lv_obj_set_style_text_font(l, font, 0);
  lv_obj_set_style_text_color(l, lv_color_hex(0xFFFFFF), 0);
  lv_obj_center(l);
  lv_obj_add_event_cb(b, on_click_, LV_EVENT_SHORT_CLICKED, (void *) (intptr_t) (group * 1000 + index));
  return b;
}

// Marks one button in a row of buttons as chosen (blue) and the rest as plain (grey).
inline void select_child(lv_obj_t *parent, int chosen) {
  uint32_t n = lv_obj_get_child_count(parent);
  for (uint32_t i = 0; i < n; i++)
    lv_obj_set_style_bg_color(lv_obj_get_child(parent, i), lv_color_hex((int) i == chosen ? 0x2F81F7 : 0x30363D), 0);
}

inline void set_enabled(lv_obj_t *btn, bool on, uint32_t color) {
  if (on) lv_obj_remove_state(btn, LV_STATE_DISABLED);
  else lv_obj_add_state(btn, LV_STATE_DISABLED);
  lv_obj_set_style_bg_color(btn, lv_color_hex(on ? color : 0x30363D), 0);
  lv_obj_set_style_bg_color(btn, lv_color_hex(0x30363D), LV_STATE_DISABLED);
}

inline void set_hidden(lv_obj_t *o, bool hidden) {
  lv_obj_set_hidden(o, hidden);
}

}  // namespace station
