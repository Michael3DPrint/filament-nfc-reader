// Station logic with no ESPHome dependency, so it can be built and tested on a PC
// (firmware/tests/station_core_test.cpp). Design 05. Include ArduinoJson before this file.
#pragma once

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <string>
#include <vector>

namespace station {

// ---------- Text ----------

inline bool is_hex(char c) { return (c >= '0' && c <= '9') || (c >= 'A' && c <= 'F'); }

// Keeps 0-9 and A-F, upper-cased. Spoolman stores the tag as a JSON string, e.g. "\"04A1B2\"".
inline std::string clean_hex(const char *in) {
  std::string out;
  if (in == nullptr) return out;
  for (const char *p = in; *p; p++) {
    char c = (char) toupper((unsigned char) *p);
    if (is_hex(c)) out += c;
  }
  return out;
}

// Bambuddy's tag rule: 8 to 30 hex characters, not all zeros.
inline bool valid_tag_uid(const std::string &uid) {
  if (uid.size() < 8 || uid.size() > 30) return false;
  bool nonzero = false;
  for (char c : uid) {
    if (!is_hex(c)) return false;
    if (c != '0') nonzero = true;
  }
  return nonzero;
}

// UTF-8 to code points; an invalid sequence becomes U+FFFD, as Java's decoder does.
inline std::vector<uint32_t> utf8_decode(const std::string &s) {
  std::vector<uint32_t> out;
  size_t i = 0;
  while (i < s.size()) {
    uint8_t c = (uint8_t) s[i];
    int n = c < 0x80 ? 0 : (c >> 5) == 0x6 ? 1 : (c >> 4) == 0xE ? 2 : (c >> 3) == 0x1E ? 3 : -1;
    if (n == 0) { out.push_back(c); i++; continue; }
    if (n < 0 || i + n >= s.size()) { out.push_back(0xFFFD); i++; continue; }
    uint32_t cp = n == 1 ? (c & 0x1F) : n == 2 ? (c & 0x0F) : (c & 0x07);
    bool ok = true;
    for (int k = 1; k <= n; k++) {
      uint8_t d = (uint8_t) s[i + k];
      if ((d & 0xC0) != 0x80) { ok = false; break; }
      cp = (cp << 6) | (d & 0x3F);
    }
    if (!ok) { out.push_back(0xFFFD); i++; continue; }
    out.push_back(cp);
    i += n + 1;
  }
  return out;
}

inline void utf8_append(std::string &out, uint32_t cp) {
  if (cp < 0x80) out += (char) cp;
  else if (cp < 0x800) { out += (char) (0xC0 | (cp >> 6)); out += (char) (0x80 | (cp & 0x3F)); }
  else if (cp < 0x10000) {
    out += (char) (0xE0 | (cp >> 12)); out += (char) (0x80 | ((cp >> 6) & 0x3F)); out += (char) (0x80 | (cp & 0x3F));
  } else {
    out += (char) (0xF0 | (cp >> 18)); out += (char) (0x80 | ((cp >> 12) & 0x3F));
    out += (char) (0x80 | ((cp >> 6) & 0x3F)); out += (char) (0x80 | (cp & 0x3F));
  }
}

inline bool is_ws(uint32_t cp) {
  return cp == 0x20 || cp == 0xA0 || cp == 0x1680 || (cp >= 0x2000 && cp <= 0x200A) || cp == 0x2028 ||
         cp == 0x2029 || cp == 0x202F || cp == 0x205F || cp == 0x3000;
}

// Same rule as mybambuddy's TagText.sanitize: drop control and replacement characters, trim, then keep
// max_len UTF-16 units. A character outside the BMP that does not fit whole leaves a lone surrogate,
// which Java writes as '?'.
inline std::string sanitize(const std::string &text, size_t max_len) {
  std::vector<uint32_t> cps;
  for (uint32_t cp : utf8_decode(text)) {
    if (cp < 0x20 || (cp >= 0x7F && cp <= 0x9F) || cp == 0xFFFD) continue;
    cps.push_back(cp);
  }
  size_t a = 0, b = cps.size();
  while (a < b && is_ws(cps[a])) a++;
  while (b > a && is_ws(cps[b - 1])) b--;
  std::string out;
  size_t units = 0;
  for (size_t i = a; i < b && units < max_len; i++) {
    if (cps[i] >= 0x10000) {
      if (units + 2 > max_len) { out += '?'; units++; break; }
      units += 2;
    } else {
      units++;
    }
    utf8_append(out, cps[i]);
  }
  return out;
}

// ---------- OpenTag3D (byte for byte mybambuddy's OpenTag3d.kt and Bambuddy's opentag3d.py) ----------

constexpr const char *OT3D_MIME = "application/opentag3d";
constexpr size_t OT3D_SIZE = 102;
constexpr size_t OT3D_MAX = 1024;

struct Ot3d {
  std::string material, modifiers, manufacturer, color_name, rgba;  // rgba: RRGGBBAA
  int diameter_um = 1750;
  int weight_g = 1000;
  int temp_c = 0;
};

inline void ot3d_put_text(std::string &buf, size_t off, size_t len, const std::string &text) {
  std::string b = sanitize(text, len);
  for (size_t i = 0; i < len; i++) buf[off + i] = i < b.size() ? b[i] : ' ';
}

inline void ot3d_put_u16(std::string &buf, size_t off, int v) {
  v = std::max(0, std::min(65535, v));
  buf[off] = (char) ((v >> 8) & 0xFF);
  buf[off + 1] = (char) (v & 0xFF);
}

inline int hexval(char c) {
  if (c >= '0' && c <= '9') return c - '0';
  if (c >= 'a' && c <= 'f') return c - 'a' + 10;
  if (c >= 'A' && c <= 'F') return c - 'A' + 10;
  return -1;
}

inline std::string ot3d_encode(const Ot3d &d) {
  std::string buf(OT3D_SIZE, '\0');
  ot3d_put_u16(buf, 0x00, 1000);
  ot3d_put_text(buf, 0x02, 5, d.material);
  ot3d_put_text(buf, 0x07, 5, d.modifiers);
  ot3d_put_text(buf, 0x1B, 16, d.manufacturer);
  ot3d_put_text(buf, 0x2B, 32, d.color_name);
  std::string rgba;
  for (char c : d.rgba)
    if (isalnum((unsigned char) c)) rgba += c;
  while (rgba.size() < 8) rgba += '0';
  rgba.resize(8);
  for (int i = 0; i < 4; i++) {
    int hi = hexval(rgba[i * 2]), lo = hexval(rgba[i * 2 + 1]);
    buf[0x4B + i] = (char) ((hi < 0 || lo < 0) ? 0 : (hi << 4 | lo));
  }
  ot3d_put_u16(buf, 0x5C, d.diameter_um);
  ot3d_put_u16(buf, 0x5E, d.weight_g);
  buf[0x60] = (char) std::max(0, std::min(255, d.temp_c / 5));
  return buf;
}

inline bool ot3d_decode(const std::string &p, Ot3d &out) {
  if (p.size() < OT3D_SIZE || p.size() > OT3D_MAX) return false;
  auto u16 = [&](size_t o) { return ((uint8_t) p[o] << 8) | (uint8_t) p[o + 1]; };
  out.material = sanitize(p.substr(0x02, 5), 5);
  out.modifiers = sanitize(p.substr(0x07, 5), 5);
  out.manufacturer = sanitize(p.substr(0x1B, 16), 16);
  out.color_name = sanitize(p.substr(0x2B, 32), 32);
  char rgba[9];
  snprintf(rgba, sizeof(rgba), "%02X%02X%02X%02X", (uint8_t) p[0x4B], (uint8_t) p[0x4C], (uint8_t) p[0x4D],
           (uint8_t) p[0x4E]);
  out.rgba = rgba;
  out.diameter_um = u16(0x5C);
  out.weight_g = u16(0x5E);
  out.temp_c = (uint8_t) p[0x60] * 5;
  return true;
}

// One line for the screen, ASCII only (the built-in fonts have no middle dot): "PLA Matte, Polymaker, Black, 1000 g".
inline std::string ot3d_summary(const Ot3d &d) {
  std::string s = d.material;
  if (!d.modifiers.empty()) s += " " + d.modifiers;
  if (!d.manufacturer.empty()) s += ", " + d.manufacturer;
  if (!d.color_name.empty()) s += ", " + d.color_name;
  s += ", " + std::to_string(d.weight_g) + " g";
  return s;
}

// Tag data from Bambuddy's spool record (GET /api/v1/spoolman/inventory/spools/{id}), as mybambuddy's
// FilamentMappers.toSpool and Spool.toTagData build it.
template<typename J> Ot3d ot3d_from_bambuddy(J sp) {
  Ot3d d;
  d.material = (const char *) (sp["material"] | "");
  d.modifiers = (const char *) (sp["subtype"] | "");
  d.manufacturer = (const char *) (sp["brand"] | "");
  d.color_name = (const char *) (sp["color_name"] | "");
  std::string hex = (const char *) (sp["rgba"] | "");
  d.rgba = hex.size() == 6 ? hex + "FF" : hex;
  d.weight_g = sp["label_weight"].template is<int>() ? sp["label_weight"].template as<int>() : 1000;
  return d;
}

// ---------- Screen formatting ----------

inline uint32_t rgb_of(const std::string &hex, uint32_t fallback = 0x444444) {
  if (hex.size() < 6) return fallback;
  for (size_t i = 0; i < 6; i++)
    if (hexval(hex[i]) < 0) return fallback;
  return (uint32_t) strtoul(hex.substr(0, 6).c_str(), nullptr, 16);
}

// "1,236" for whole grams; the screens show weights this way.
inline std::string grams(float g) {
  if (std::isnan(g)) return "--";
  long v = lroundf(g);
  bool neg = v < 0;
  std::string d = std::to_string(neg ? -v : v), out;
  for (size_t i = 0; i < d.size(); i++) {
    if (i && (d.size() - i) % 3 == 0) out += ',';
    out += d[i];
  }
  return (neg ? "-" : "") + out + " g";
}


// ---------- Scale (decision 5) ----------

// The two calibration readings and the zero point, taken from the ESPHome globals.
struct Calibration {
  float zero, empty, known;
  // Calibrated once the stored empty and known readings differ.
  bool ok() const { return fabsf(known - empty) >= 1.0f; }
  // Grams from a smoothed raw reading: (raw - zero) scaled by the two calibration points. NAN when not calibrated.
  float grams(float raw, float known_g) const {
    if (!ok() || std::isnan(raw)) return NAN;
    return (raw - zero) * known_g / (known - empty);
  }
};

// What the scale shows now: calibrated, grams (NAN when none), and whether the reading is stable.
struct Reading {
  bool cal;
  float gross;
  bool stable;
  // "1,236 g   stable", "--" when not calibrated.
  std::string gross_text() const {
    std::string t = cal ? grams(gross) : std::string("--");
    if (cal && !std::isnan(gross)) t += stable ? "   stable" : "   settling";
    return t;
  }
};

// Why Save weight is blocked, in the order the checks run.
enum class SaveBlock { OK, NOT_CALIBRATED, NO_EMPTY_WEIGHT, SETTLING, LIGHTER_THAN_EMPTY };

// Save weight needs a calibrated, stable reading, a known empty weight, and a gross no lighter than that.
inline SaveBlock save_block(const Reading &r, float empty) {
  if (!r.cal || std::isnan(r.gross)) return SaveBlock::NOT_CALIBRATED;
  if (std::isnan(empty)) return SaveBlock::NO_EMPTY_WEIGHT;
  if (!r.stable) return SaveBlock::SETTLING;
  if (r.gross < empty) return SaveBlock::LIGHTER_THAN_EMPTY;
  return SaveBlock::OK;
}

inline const char *save_block_text(SaveBlock b) {
  switch (b) {
    case SaveBlock::NOT_CALIBRATED: return "Calibrate the scale first";
    case SaveBlock::NO_EMPTY_WEIGHT: return "No empty spool weight";
    case SaveBlock::SETTLING: return "Settling";
    case SaveBlock::LIGHTER_THAN_EMPTY: return "Lighter than the empty spool: zero the scale with nothing on it";
    default: return "";
  }
}

// The line under the Spool screen's weight rows: what to do next (design 07).
inline std::string next_step(SaveBlock b) {
  switch (b) {
    case SaveBlock::NOT_CALIBRATED: return "Next: tap Back, then Config, and calibrate the scale";
    case SaveBlock::NO_EMPTY_WEIGHT: return "Next: tap Set empty weight";
    case SaveBlock::SETTLING: return "Next: wait until the reading is stable";
    case SaveBlock::LIGHTER_THAN_EMPTY: return "Next: take the spool off, tap Zero, then put it back";
    default: return "Next: tap Save weight";
  }
}

// The screen on show, set by each page's on_load. Code asks this one value instead of asking each page.
enum class Screen { NONE, MAIN, SCAN, CONFIRM, ASK, RESULT, SPOOL, PICK, LINK, WRITE, EMPTY, SCALE };
// What the two-button question screen is asking (the `ask_action` value).
enum class Ask : int { NONE = 0, LINK = 1, REWRITE_FIRST = 2, REWRITE_SECOND = 3, LOAD = 4 };

// One rule for "the server accepted it": any 2xx. One wording for "it did not".
inline bool http_ok(int code) { return code >= 200 && code < 300; }
inline std::string fail_text(const std::string &action, int code) {
  return action + ": HTTP " + std::to_string(code);
}

// Wraps a JSON array reply in an object so the parser can take it. Reserves once:
// copying a ~65 KB Spoolman reply with operator+ made three copies and ran out of memory.
inline std::string wrap_array(const std::string &body) {
  std::string wrapped;
  wrapped.reserve(body.size() + 8);
  wrapped += "{\"a\":";
  wrapped += body;
  wrapped += "}";
  return wrapped;
}

// ---------- Spools (Spoolman records) ----------

struct Spool {
  int id = 0;
  int vendor_id = 0;
  std::string name, vendor, material, color_hex, tag;
  float spool_weight = NAN, fil_spool_weight = NAN, vendor_weight = NAN;
  float remaining = NAN, initial = NAN, fil_weight = NAN;
  bool archived = false;

  // The title for a slot: the Spoolman vendor and filament name, without repeating the vendor.
  std::string full_name() const {
    if (vendor.empty() && name.empty()) return id > 0 ? "Spool #" + std::to_string(id) : "";
    if (vendor.empty()) return name;
    if (name.empty()) return vendor;
    if (name.compare(0, vendor.size(), vendor) == 0) return name;
    return vendor + " " + name;
  }

  // Decision 3: spool, then filament, then vendor. NAN when none is stored (Save is blocked).
  float empty_weight(const char **src = nullptr) const {
    if (!std::isnan(spool_weight)) { if (src) *src = "spool"; return spool_weight; }
    if (!std::isnan(fil_spool_weight)) { if (src) *src = "filament"; return fil_spool_weight; }
    if (!std::isnan(vendor_weight)) { if (src) *src = "brand"; return vendor_weight; }
    if (src) *src = "";
    return NAN;
  }

  // Decision 8: the label weight starts at the spool's initial weight, then the filament's, then 1,000 g.
  int label_default() const {
    if (!std::isnan(initial) && initial > 0) return (int) lroundf(initial);
    if (!std::isnan(fil_weight) && fil_weight > 0) return (int) lroundf(fil_weight);
    return 1000;
  }
};

template<typename J> float num_or_nan(J v) { return v.template is<float>() ? v.template as<float>() : NAN; }

template<typename J> Spool spool_from_json(J sp) {
  Spool s;
  s.id = sp["id"] | 0;
  s.archived = sp["archived"] | false;
  auto fil = sp["filament"];
  auto ven = fil["vendor"];
  s.name = (const char *) (fil["name"] | "");
  s.material = (const char *) (fil["material"] | "");
  s.color_hex = (const char *) (fil["color_hex"] | "");
  if (!s.color_hex.empty() && s.color_hex[0] == '#') s.color_hex = s.color_hex.substr(1);
  s.vendor = (const char *) (ven["name"] | "");
  s.vendor_id = ven["id"] | 0;
  s.tag = clean_hex(sp["extra"]["tag"] | "");
  s.spool_weight = num_or_nan(sp["spool_weight"]);
  s.fil_spool_weight = num_or_nan(fil["spool_weight"]);
  s.vendor_weight = num_or_nan(ven["empty_spool_weight"]);
  s.remaining = num_or_nan(sp["remaining_weight"]);
  s.initial = num_or_nan(sp["initial_weight"]);
  s.fil_weight = num_or_nan(fil["weight"]);
  return s;
}

// ---- AMS slot names (design 08) ----
// The small grey line under the title: what the printer's AMS reports for the slot.
inline std::string ams_data_text(const std::string &type, const std::string &sub) {
  if (type.empty() && sub.empty()) return "AMS data: none";
  return "AMS data: " + type + (!type.empty() && !sub.empty() ? ", " : "") + sub;
}

// Bambuddy's list of slot assignments (GET .../spoolman/inventory/slot-assignments/all) to the
// Spoolman spool id in each of the four trays of AMS unit 0. 0 means nothing assigned.
// The field names come from a Bambuddy issue sample and are read defensively; see docs/reference/API.md.
template<typename A> void slot_spool_ids(A arr, int printer_id, int out[4]) {
  for (int i = 0; i < 4; i++) out[i] = 0;
  for (auto a : arr) {
    int pid = a["printer_id"] | printer_id;
    if (pid != printer_id) continue;
    int ams = a["ams_id"] | -1;
    int tray = a["tray_id"] | -1;
    if (ams != 0 || tray < 0 || tray > 3) continue;
    int sid = a["spoolman_spool_id"] | (a["spool_id"] | 0);
    if (sid > 0) out[tray] = sid;
  }
}

// The match for a scanned UID in a Spoolman spool list; id 0 when none. Archived spools are skipped.
template<typename A> Spool find_by_tag(A arr, const std::string &uid) {
  for (auto sp : arr) {
    if (sp["archived"] | false) continue;
    if (clean_hex(sp["extra"]["tag"] | "") == uid) return spool_from_json(sp);
  }
  return Spool();
}

// Decision 7: unarchived spools with no tag, newest (highest id) first, at most max_n.
template<typename A> std::vector<Spool> untagged(A arr, size_t max_n = 20) {
  std::vector<Spool> out;
  for (auto sp : arr) {
    if (sp["archived"] | false) continue;
    if (!clean_hex(sp["extra"]["tag"] | "").empty()) continue;
    out.push_back(spool_from_json(sp));
  }
  std::sort(out.begin(), out.end(), [](const Spool &a, const Spool &b) { return a.id > b.id; });
  if (out.size() > max_n) out.resize(max_n);
  return out;
}

// Bambuddy catalog entries whose name starts with the vendor name (case-insensitive), at most max_n.
struct CatalogHint { std::string name; int weight; };
template<typename A> std::vector<CatalogHint> catalog_hints(A arr, const std::string &vendor, size_t max_n = 3) {
  std::vector<CatalogHint> out;
  if (vendor.empty()) return out;
  auto lower = [](std::string s) { for (auto &c : s) c = (char) tolower((unsigned char) c); return s; };
  std::string v = lower(vendor);
  for (auto e : arr) {
    std::string n = (const char *) (e["name"] | "");
    if (lower(n).rfind(v, 0) != 0 || !e["weight"].template is<float>()) continue;
    out.push_back({n, (int) lroundf(e["weight"].template as<float>())});
    if (out.size() >= max_n) break;
  }
  return out;
}

// ---------- Empty spool weight, New spool tab ----------

enum class NewSpoolCheck { OK, NOT_CALIBRATED, SETTLING, LIGHTER_THAN_LABEL, OUT_OF_RANGE };

inline NewSpoolCheck new_spool_check(const Reading &r, int label) {
  if (!r.cal || std::isnan(r.gross)) return NewSpoolCheck::NOT_CALIBRATED;
  if (!r.stable) return NewSpoolCheck::SETTLING;
  if (r.gross < label) return NewSpoolCheck::LIGHTER_THAN_LABEL;
  float e = r.gross - label;
  if (e < 0 || e > 1000) return NewSpoolCheck::OUT_OF_RANGE;
  return NewSpoolCheck::OK;
}

inline const char *new_spool_reason(NewSpoolCheck c) {
  switch (c) {
    case NewSpoolCheck::NOT_CALIBRATED: return "Calibrate the scale first";
    case NewSpoolCheck::SETTLING: return "Settling";
    case NewSpoolCheck::LIGHTER_THAN_LABEL: return "Lighter than the label: not a full spool, or calibrate the scale";
    case NewSpoolCheck::OUT_OF_RANGE: return "Empty spool weight would be over 1,000 g";
    default: return "";
  }
}

// ---------- Request bodies ----------

inline std::string body_weight(float gross) {
  return "{\"weight_grams\":" + std::to_string((int) lroundf(gross)) + "}";
}
inline std::string body_new_spool(int empty_g, int label_g) {
  return "{\"spool_weight\":" + std::to_string(empty_g) + ",\"initial_weight\":" + std::to_string(label_g) +
         ",\"used_weight\":0}";
}
inline std::string body_spool_weight(int empty_g) { return "{\"spool_weight\":" + std::to_string(empty_g) + "}"; }
inline std::string body_vendor_weight(int empty_g) {
  return "{\"empty_spool_weight\":" + std::to_string(empty_g) + "}";
}
inline std::string body_tag(const std::string &uid) { return "{\"tag_uid\":\"" + uid + "\"}"; }

// ---------- Write, check, retry once (decision 10) ----------

enum class Act {
  NONE,
  ARM,         // pn532 write_mode(payload) then forget the last UID; show "Writing"
  FORGET,      // forget the last UID so the tag is read back; show "Checking"
  READ_FORGET, // no write callback came: read_mode, forget, show "Checking"
  RETRY,       // show "First write failed, rewriting", then ARM again
  LINK,        // read-back matched on a new tag: show "Written", send the tag PATCH
  DONE,        // read-back matched on a rewrite: show "Written"
  FAIL,        // stop; message() says why
};

class WriteJob {
 public:
  static constexpr uint32_t WRITE_WAIT_MS = 10000;
  static constexpr uint32_t CHECK_WAIT_MS = 5000;

  void start(int spool_id, const std::string &uid, const std::string &payload, bool link, uint32_t now) {
    spool_id_ = spool_id; uid_ = uid; payload_ = payload; link_ = link;
    attempt_ = 1; phase_ = ARMED; t_ = now; msg_.clear();
  }
  bool active() const { return phase_ == ARMED || phase_ == CHECKING; }
  void cancel() { phase_ = IDLE; }
  int spool_id() const { return spool_id_; }
  const std::string &uid() const { return uid_; }
  const std::string &payload() const { return payload_; }
  bool link() const { return link_; }
  int attempt() const { return attempt_; }
  const std::string &message() const { return msg_; }

  Act on_finished_write(uint32_t now) {
    if (phase_ != ARMED) return Act::NONE;
    phase_ = CHECKING; t_ = now;
    return Act::FORGET;
  }

  Act tick(uint32_t now) {
    if (phase_ == ARMED && now - t_ > WRITE_WAIT_MS) { phase_ = CHECKING; t_ = now; return Act::READ_FORGET; }
    if (phase_ == CHECKING && now - t_ > CHECK_WAIT_MS) return mismatch_(now, "Tag not read back");
    return Act::NONE;
  }

  // A tag was read while checking. record is the OpenTag3D payload found on it, empty when none.
  Act on_tag(const std::string &uid, const std::string &record, uint32_t now) {
    if (phase_ != CHECKING) return Act::NONE;
    if (uid != uid_) {
      phase_ = FAILED;
      msg_ = "A different tag was written (" + uid + "); nothing linked";
      return Act::FAIL;
    }
    if (record == payload_) {
      phase_ = DONE_;
      msg_ = "Written";
      return link_ ? Act::LINK : Act::DONE;
    }
    return mismatch_(now, "Tag does not match what was written");
  }

 private:
  enum Phase { IDLE, ARMED, CHECKING, DONE_, FAILED };
  Act mismatch_(uint32_t now, const char *why) {
    if (attempt_ == 1) {
      attempt_ = 2; phase_ = ARMED; t_ = now;
      msg_ = "First write failed, rewriting";
      return Act::RETRY;
    }
    phase_ = FAILED;
    msg_ = std::string("Write failed twice; nothing linked\n") + why + ". Tag too small or locked?";
    return Act::FAIL;
  }
  Phase phase_ = IDLE;
  int spool_id_ = 0, attempt_ = 0;
  bool link_ = false;
  uint32_t t_ = 0;
  std::string uid_, payload_, msg_;
};

}  // namespace station
