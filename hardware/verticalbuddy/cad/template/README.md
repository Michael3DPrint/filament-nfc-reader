# Template

`Metadata/project_settings.config`, `slice_info.config` and `filament_sequence.json` come from the owner's saved Bambu Studio 2.9.2 project (FilamentNFC_Full_Print: Bambu Lab X2D 0.4 nozzle, 0.20mm Standard @BBL X2D, Polymaker PLA Pro Black preset, Supertack plate). `[Content_Types].xml` is from the earlier template. `make3mf.py` reads them, overrides the nozzle temperature to 220 C and the maximum volumetric speed to 15 mm3/s (Polymaker PLA Pro: 210 to 230 C), turns support off for the whole project (the parts are designed without it) and writes `3mf/VerticalBuddy.3mf`.
