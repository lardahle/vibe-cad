# This copy's printer: Bambu Lab X1 Carbon

Design for the X1 Carbon by default, without asking which printer to use.

- **Size:** up to 256 × 256 × 256 mm. Bambu's profile reserves the front-left
  18 × 28 mm of the bed, so check placement in Bambu Studio for parts over about
  225 mm in both X and Y.
- **Print with Bambu Studio**, not OrcaSlicer: export a 3MF to `models/output/`
  and open it in Bambu Studio. The user picks their own printer, filament and
  process presets there, slices, and starts the print.
- **Nozzle:** assume 0.4 mm unless the user says otherwise.
- **Material:** ask which filament it is for when that changes the design, such
  as clips, hinges, outdoor parts or anything near heat.
- **Colours:** design for one filament unless the user says they have an AMS.
  With one, export each colour as its own body in the 3MF.
- **Ideas log:** do not write to `pcba-ideas/LOG.md` unless the user asks.
