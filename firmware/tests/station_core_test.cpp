// Host tests for firmware/station_core.h. Run by scripts/check.sh.
// The OpenTag3D expectations are mybambuddy's OpenTag3dTest.kt, whose hex came from Bambuddy's encoder.
#include "vendor/ArduinoJson.h"
#include "../station_core.h"
#include <cstdio>
#include <cstdlib>

using namespace station;
static int fails = 0;
#define CHECK(...) do { if (!(__VA_ARGS__)) { printf("FAIL %s:%d  %s\n", __FILE__, __LINE__, #__VA_ARGS__); fails++; } } while (0)

static std::string hex(const std::string &b) {
  std::string s; char t[3];
  for (unsigned char c : b) { snprintf(t, 3, "%02X", c); s += t; }
  return s;
}

static Ot3d sample() {
  Ot3d d; d.material = "PLA"; d.modifiers = "Metal"; d.manufacturer = "Bambu Lab";
  d.color_name = "Iron Gray Metallic"; d.rgba = "43403DFF"; d.diameter_um = 1750; d.weight_g = 1000; d.temp_c = 190;
  return d;
}

static void opentag3d() {
  const char *bambuddy =
      "03E8504C4120204D6574616C00000000000000000000000000000042616D6275204C61622020202020202049726F6E2047726179204D6574616C6C6963202020202020202020202020202043403DFF0000000000000000000000000006D603E8260000000000";
  std::string enc = ot3d_encode(sample());
  CHECK(enc.size() == OT3D_SIZE);
  CHECK(hex(enc) == bambuddy);

  Ot3d back; CHECK(ot3d_decode(enc, back));
  CHECK(back.material == "PLA" && back.modifiers == "Metal" && back.manufacturer == "Bambu Lab");
  CHECK(back.color_name == "Iron Gray Metallic" && back.rgba == "43403DFF");
  CHECK(back.diameter_um == 1750 && back.weight_g == 1000 && back.temp_c == 190);

  CHECK(!ot3d_decode(std::string(OT3D_SIZE - 1, '\0'), back));
  CHECK(!ot3d_decode(std::string(OT3D_MAX + 1, '\0'), back));
  CHECK(ot3d_decode(std::string(OT3D_MAX, '\0'), back));

  Ot3d longer = sample();
  longer.material = "POLYCARBONATE";
  longer.manufacturer = "\xC3\x84\xC3\xA4\xC3\xA4\xC3\xA4\xC3\xA4\xC3\xA4\xC3\xA4\xC3\xA4\xC3\xA4\xC3\xA4\xC3\xA4"
                        "\xC3\xA4\xC3\xA4\xC3\xA4\xC3\xA4\xC3\xA4\xC3\xA4\xC3\xA4\xC3\xA4\xC3\xA4\xC3\xA4";
  longer.color_name = std::string(200, 'x');
  CHECK(ot3d_decode(ot3d_encode(longer), back));
  CHECK(back.material == "POLYC" && back.modifiers == "Metal" && back.rgba == "43403DFF");
  CHECK(back.color_name.size() == 32 && back.manufacturer.size() <= 16);

  std::string raw = ot3d_encode(sample());
  raw[0x2B] = 0x07; raw[0x2C] = 0x1B;
  CHECK(ot3d_decode(raw, back));
  for (char c : back.color_name) CHECK((unsigned char) c >= 0x20);

  Ot3d big = sample(); big.weight_g = 10000000; big.temp_c = 99999; big.diameter_um = 500000;
  CHECK(ot3d_decode(ot3d_encode(big), back));
  CHECK(back.weight_g == 65535 && back.temp_c == 255 * 5 && back.diameter_um == 65535);
  CHECK(ot3d_encode(big) == ot3d_encode(back));

  CHECK(sanitize("  abc\x00\n ", 10) == "abc");
  CHECK(sanitize(std::string("  abc\0\n ", 8), 10) == "abc");
  CHECK(sanitize("abcdef", 2) == "ab");
  CHECK(sanitize("ab\xF0\x9F\x98\x80", 3) == "ab?");  // emoji that does not fit whole, as Java writes it

  // NDEF record (3 header + 21 type + 102 payload) plus ESPHome's TLV and terminator, rounded to 16.
  size_t rec = 3 + 21 + OT3D_SIZE, buf = rec + 2 + 1;
  buf = (buf + 15) / 16 * 16;
  CHECK(buf == 144);  // NTAG213 user memory
}

static const char *SPOOLS = R"([
 {"id":12,"archived":false,"spool_weight":null,"remaining_weight":845,"initial_weight":1000,
  "extra":{"tag":"\"04a1b2c3d4e5f6\""},
  "filament":{"name":"PolyLite PLA Galaxy Black","material":"PLA","color_hex":"1a1a2e","spool_weight":212,"weight":1000,
   "vendor":{"id":2,"name":"Polymaker","empty_spool_weight":137}}},
 {"id":41,"archived":false,"extra":{},"remaining_weight":1000,
  "filament":{"name":"PLA+ White","material":"PLA","color_hex":"#FFFFFF","vendor":{"id":5,"name":"Sunlu"}}},
 {"id":43,"archived":false,"extra":{"tag":"\"\""},"spool_weight":165,
  "filament":{"name":"PETG","material":"PETG","weight":750,"vendor":{"id":5,"name":"Sunlu"}}},
 {"id":44,"archived":true,"extra":{},"filament":{"name":"old"}},
 {"id":45,"archived":true,"extra":{"tag":"\"DEADBEEF\""},"filament":{"name":"old tagged"}}
])";

static void spools() {
  JsonDocument doc; CHECK(!deserializeJson(doc, SPOOLS));
  JsonArray arr = doc.as<JsonArray>();

  Spool s = find_by_tag(arr, "04A1B2C3D4E5F6");
  CHECK(s.id == 12 && s.vendor == "Polymaker" && s.vendor_id == 2 && s.color_hex == "1a1a2e");
  const char *src = nullptr;
  CHECK(s.empty_weight(&src) == 212.0f && std::string(src) == "filament");
  CHECK(s.label_default() == 1000);
  CHECK(find_by_tag(arr, "DEADBEEF").id == 0);  // archived
  CHECK(find_by_tag(arr, "00").id == 0);

  Spool sunlu = spool_from_json(arr[1]);
  CHECK(std::isnan(sunlu.empty_weight(&src)) && std::string(src).empty());
  CHECK(sunlu.color_hex == "FFFFFF" && sunlu.label_default() == 1000);
  Spool petg = spool_from_json(arr[2]);
  CHECK(petg.empty_weight(&src) == 165.0f && std::string(src) == "spool");
  CHECK(petg.label_default() == 750);
  Spool brand = s; brand.fil_spool_weight = NAN;
  CHECK(brand.empty_weight(&src) == 137.0f && std::string(src) == "brand");

  auto u = untagged(arr);
  CHECK(u.size() == 2 && u[0].id == 43 && u[1].id == 41);
  CHECK(untagged(arr, 1).size() == 1);

  JsonDocument cat;
  CHECK(!deserializeJson(cat, R"([{"name":"Bambu Lab - Plastic","weight":250},{"name":"Sunlu - Plastic","weight":117},
    {"name":"Sunlu - Plastic V2","weight":165},{"name":"sunlu - Plastic V3","weight":179.4},{"name":"Sunlu - V4","weight":1}])"));
  auto h = catalog_hints(cat.as<JsonArray>(), "Sunlu");
  CHECK(h.size() == 3 && h[0].weight == 117 && h[2].weight == 179);
  CHECK(catalog_hints(cat.as<JsonArray>(), "Giantarm").empty());
  CHECK(catalog_hints(cat.as<JsonArray>(), "").empty());
}

static void bambuddy_tag_data() {
  JsonDocument doc;
  CHECK(!deserializeJson(doc, R"({"id":12,"material":"PLA","subtype":"Metal","brand":"Bambu Lab",
    "color_name":"Iron Gray Metallic","rgba":"43403DFF","label_weight":1000})"));
  Ot3d d = ot3d_from_bambuddy(doc.as<JsonObject>());
  CHECK(d.temp_c == 0 && d.weight_g == 1000 && d.diameter_um == 1750 && d.rgba == "43403DFF");
  Ot3d expect = sample(); expect.temp_c = 0;
  CHECK(ot3d_encode(d) == ot3d_encode(expect));
  JsonDocument nulls;
  CHECK(!deserializeJson(nulls, R"({"id":1,"material":"PETG","brand":null,"rgba":"FF0000","label_weight":null})"));
  Ot3d n = ot3d_from_bambuddy(nulls.as<JsonObject>());
  CHECK(n.weight_g == 1000 && n.rgba == "FF0000FF" && n.manufacturer.empty());
}

static void rules_and_bodies() {
  CHECK(new_spool_check(Reading{false, 1200, true}, 1000) == NewSpoolCheck::NOT_CALIBRATED);
  CHECK(new_spool_check(Reading{true, 1200, false}, 1000) == NewSpoolCheck::SETTLING);
  CHECK(new_spool_check(Reading{true, 990, true}, 1000) == NewSpoolCheck::LIGHTER_THAN_LABEL);
  CHECK(new_spool_check(Reading{true, 2100, true}, 1000) == NewSpoolCheck::OUT_OF_RANGE);
  CHECK(new_spool_check(Reading{true, 1236, true}, 1000) == NewSpoolCheck::OK);
  CHECK(new_spool_check(Reading{true, 1000, true}, 1000) == NewSpoolCheck::OK);

  CHECK(body_weight(1011.6f) == "{\"weight_grams\":1012}");
  CHECK(body_new_spool(236, 1000) == "{\"spool_weight\":236,\"initial_weight\":1000,\"used_weight\":0}");
  CHECK(body_spool_weight(117) == "{\"spool_weight\":117}");
  CHECK(body_vendor_weight(236) == "{\"empty_spool_weight\":236}");
  CHECK(body_tag("04A1B2C3") == "{\"tag_uid\":\"04A1B2C3\"}");

  CHECK(!Calibration{0, 0, 0}.ok() && !Calibration{0, 100, 100.5f}.ok() && Calibration{0, 8000, 108000}.ok());
  CHECK(std::isnan(Calibration{0, 0, 0}.grams(5000, 1000)));
  CHECK(fabsf(Calibration{8000, 8000, 108000}.grams(58000, 1000) - 500) < 0.01f);
  CHECK(fabsf(Calibration{9000, 8000, 108000}.grams(58000, 1000) - 490) < 0.01f);  // zeroed later
  CHECK(save_block(Reading{false, 900, true}, 200) == SaveBlock::NOT_CALIBRATED);
  CHECK(save_block(Reading{true, NAN, true}, 200) == SaveBlock::NOT_CALIBRATED);
  CHECK(save_block(Reading{true, 900, true}, NAN) == SaveBlock::NO_EMPTY_WEIGHT);
  CHECK(save_block(Reading{true, 900, false}, 200) == SaveBlock::SETTLING);
  CHECK(save_block(Reading{true, 100, true}, 200) == SaveBlock::LIGHTER_THAN_EMPTY);
  CHECK(save_block(Reading{true, 900, true}, 200) == SaveBlock::OK);
  CHECK(std::string(save_block_text(SaveBlock::NOT_CALIBRATED)) == "Calibrate the scale first");
  CHECK(std::string(save_block_text(SaveBlock::NO_EMPTY_WEIGHT)) == "No empty spool weight");
  CHECK(std::string(save_block_text(SaveBlock::SETTLING)) == "Settling");
  CHECK(std::string(save_block_text(SaveBlock::LIGHTER_THAN_EMPTY)).rfind("Lighter than the empty spool", 0) == 0);
  CHECK(std::string(save_block_text(SaveBlock::OK)).empty());
  CHECK(Reading{true, 1236, true}.gross_text() == "1,236 g   stable");
  CHECK(Reading{true, 1236, false}.gross_text() == "1,236 g   settling");
  CHECK(Reading{true, NAN, false}.gross_text() == "--");
  CHECK(Reading{false, 1236, true}.gross_text() == "--");
  CHECK(http_ok(200) && http_ok(201) && http_ok(204) && http_ok(299));
  CHECK(!http_ok(199) && !http_ok(300) && !http_ok(404) && !http_ok(-1) && !http_ok(0));
  CHECK(fail_text("Save failed", 403) == "Save failed: HTTP 403");
  CHECK(wrap_array("[1,2]") == "{\"a\":[1,2]}");
  CHECK(wrap_array("") == "{\"a\":}");
  {
    std::string big(70000, 'x');
    std::string w = wrap_array(big);
    CHECK(w.size() == big.size() + 6);
    CHECK(w.capacity() < big.size() * 2);
  }
  CHECK(next_step(SaveBlock::OK) == "Next: tap Save weight");
  CHECK(next_step(SaveBlock::NOT_CALIBRATED).rfind("Next: tap Back, then Config", 0) == 0);
  CHECK(next_step(SaveBlock::NO_EMPTY_WEIGHT) == "Next: tap Set empty weight");
  CHECK(next_step(SaveBlock::SETTLING) == "Next: wait until the reading is stable");
  CHECK(next_step(SaveBlock::LIGHTER_THAN_EMPTY).rfind("Next: take the spool off", 0) == 0);
  CHECK(valid_tag_uid("8948E0E6") && valid_tag_uid("04A1B2C3D4E5F6"));
  CHECK(!valid_tag_uid("0000000000") && !valid_tag_uid("ABC") && !valid_tag_uid("04a1b2c3"));
  CHECK(clean_hex("\"04:a1-b2\"") == "04A1B2");
  CHECK(grams(1236.4f) == "1,236 g" && grams(12) == "12 g" && grams(-5) == "-5 g" && grams(NAN) == "--");
  CHECK(grams(1234567) == "1,234,567 g");
  CHECK(rgb_of("1a1a2e") == 0x1A1A2E && rgb_of("zz0000") == 0x444444 && rgb_of("") == 0x444444);
}

static void write_job() {
  std::string p = ot3d_encode(sample());
  WriteJob j;
  // Good write, first try, new tag: link.
  j.start(41, "04A1B2C3", p, true, 0);
  CHECK(j.active() && j.tick(5000) == Act::NONE);
  CHECK(j.on_tag("04A1B2C3", p, 6000) == Act::NONE);       // not checking yet
  CHECK(j.on_finished_write(7000) == Act::FORGET);
  CHECK(j.on_tag("04A1B2C3", p, 8000) == Act::LINK && j.message() == "Written");
  CHECK(!j.active());

  // Rewrite: no link.
  j.start(12, "04A1B2C3", p, false, 0);
  j.on_finished_write(100);
  CHECK(j.on_tag("04A1B2C3", p, 200) == Act::DONE);

  // First check fails, retry succeeds.
  j.start(41, "04A1B2C3", p, true, 0);
  j.on_finished_write(100);
  CHECK(j.on_tag("04A1B2C3", "", 200) == Act::RETRY && j.message() == "First write failed, rewriting");
  CHECK(j.attempt() == 2 && j.active());
  CHECK(j.on_finished_write(300) == Act::FORGET);
  CHECK(j.on_tag("04A1B2C3", p, 400) == Act::LINK);

  // Fails twice.
  j.start(41, "04A1B2C3", p, true, 0);
  j.on_finished_write(100);
  CHECK(j.on_tag("04A1B2C3", "x", 200) == Act::RETRY);
  j.on_finished_write(300);
  CHECK(j.on_tag("04A1B2C3", "x", 400) == Act::FAIL);
  CHECK(j.message().rfind("Write failed twice; nothing linked", 0) == 0);

  // No write callback (format failed): read anyway after 10 s, then the check fails and it retries.
  j.start(41, "04A1B2C3", p, true, 1000);
  CHECK(j.tick(11000) == Act::NONE);
  CHECK(j.tick(11001) == Act::READ_FORGET);
  CHECK(j.on_tag("04A1B2C3", "", 12000) == Act::RETRY);

  // Tag never read back: the check gives up after 5 s and retries, then fails.
  j.start(41, "04A1B2C3", p, true, 0);
  j.on_finished_write(100);
  CHECK(j.tick(5101) == Act::RETRY);
  j.on_finished_write(6000);
  CHECK(j.tick(11001) == Act::FAIL);

  // A different tag was written: stop at once, no retry.
  j.start(41, "04A1B2C3", p, true, 0);
  j.on_finished_write(100);
  CHECK(j.on_tag("DEADBEEF", p, 200) == Act::FAIL);
  CHECK(j.message() == "A different tag was written (DEADBEEF); nothing linked");

  // Cancel.
  j.start(41, "04A1B2C3", p, true, 0);
  j.cancel();
  CHECK(!j.active() && j.on_finished_write(10) == Act::NONE && j.tick(99999) == Act::NONE);

  // millis() wraps.
  j.start(41, "04A1B2C3", p, true, 0xFFFFFF00u);
  CHECK(j.tick(0x00000010u) == Act::NONE);
  CHECK(j.tick(0x00002800u) == Act::READ_FORGET);
}

static void slot_names() {
  Spool a; a.id = 14; a.vendor = "Bambu Lab"; a.name = "PLA Basic Black";
  CHECK(a.full_name() == "Bambu Lab PLA Basic Black");
  a.name = "Bambu Lab PLA Basic"; CHECK(a.full_name() == "Bambu Lab PLA Basic");
  a.vendor = ""; CHECK(a.full_name() == "Bambu Lab PLA Basic");
  a.vendor = "Polymaker"; a.name = ""; CHECK(a.full_name() == "Polymaker");
  a.vendor = ""; CHECK(a.full_name() == "Spool #14");
  CHECK(ams_data_text("PLA", "PLA Basic") == "AMS data: PLA, PLA Basic");
  CHECK(ams_data_text("PLA", "") == "AMS data: PLA");
  CHECK(ams_data_text("", "PLA Basic") == "AMS data: PLA Basic");
  CHECK(ams_data_text("", "") == "AMS data: none");

  JsonDocument doc;
  const char *json = "[{\"printer_id\":1,\"ams_id\":0,\"tray_id\":2,\"spoolman_spool_id\":14},"
                     "{\"printer_id\":1,\"ams_id\":0,\"tray_id\":0,\"spool_id\":7},"
                     "{\"printer_id\":2,\"ams_id\":0,\"tray_id\":1,\"spoolman_spool_id\":99},"
                     "{\"printer_id\":1,\"ams_id\":1,\"tray_id\":3,\"spoolman_spool_id\":98},"
                     "{\"printer_id\":1,\"ams_id\":0,\"tray_id\":9,\"spoolman_spool_id\":97},"
                     "{\"printer_id\":1,\"ams_id\":0,\"tray_id\":3}]";
  CHECK(deserializeJson(doc, json) == DeserializationError::Ok);
  int ids[4];
  slot_spool_ids(doc.as<JsonArray>(), 1, ids);
  CHECK(ids[0] == 7 && ids[1] == 0 && ids[2] == 14 && ids[3] == 0);
}

int main() {
  opentag3d();
  spools();
  bambuddy_tag_data();
  rules_and_bodies();
  write_job();
  slot_names();
  if (fails) { printf("%d check(s) failed\n", fails); return 1; }
  printf("station_core: all checks passed\n");
  return 0;
}
