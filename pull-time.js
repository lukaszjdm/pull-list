/* Pull time by part type. Loaded before app.js.
   quick = about 5-15 min, moderate = about 15-40 min, heavy = 45+ min.
   These are typical hand-tool times, not measured ones. A time picked in the
   part's edit form always wins over this table. Unlisted parts are moderate. */
(() => {
  'use strict';
  const QUICK = `Center console armrest lid|Radio / display|Center dash bezel|Door mirror assembly|Instrument cluster|Instrument cluster / clock trim|
Shifter knob / boot|Shifter bezel|Door handle trim / cap|Cup holder|HVAC vent / dash trim|Sun visor|Tail light|Tail light center bar|Navigation radio / display|
Driver master window switch|Window switch|Interior rear-view mirror|Emblem / badge|Overhead console|Power seat switch|Climate control unit|
Radio / climate control panel|Engine computer (ECU / ECM / PCM)|Interior trim piece|Third brake light|Steering column cover / shroud|Infotainment display|
Seat headrest|Spare tire jack / tool kit|Accelerator pedal assembly|Center console tray / bin|Dome / map light|Door mirror glass|A-pillar trim|
Drive-mode / 4WD selector switch|Antenna base / mast|Fuel filler door / lid|Blind-spot monitor module|Engine appearance cover|Cargo cover / parcel shelf|
HVAC control knob / button|Mass airflow sensor|Infotainment control module (APIM / HMI / MMI)|Infotainment controller / knob|Paddle shifters|
Backup / rear-view camera|Bluetooth / hands-free module|Dashboard clock / chronometer|Cooling fan fuse / relay block|Pedal pad / cover|
Rear A/C / heater fan switch|Trailer brake controller|Interior door pull / grab handle|Glove box latch / handle|Glove box|Lighting / multifunction switch|
Air cleaner housing|Air intake tube / resonator|Battery tray / box|Corner / marker light|Passenger airbag on/off switch|Hazard warning switch|Mirror turn signal lens|
Cargo floor board / spare tire cover|Console roll-top / sliding cover|Relay module / relay box|Charge port door|Roof rack end cap / cover|Window sunshade / blind|
Convertible wind deflector|Door armrest / trim|Navigation disc drive|Accelerator / throttle cable|Ignition control module (EZL)|Oxygen sensor|Knee bolster`;
  const HEAVY = `Engine wiring harness|Wiring harness|Body / interior wiring harness|Transmission wiring harness|Manual clutch pedal assembly|Steering rack / gear|
Electric power-steering column / module|Sunroof glass panel|Sunroof motor / module|Intake manifold|Intake manifold runner control|Door shell / assembly|
Turbocharger|Supercharger|High-pressure fuel pump|Fuel pump module / sending unit|Transfer-case shift motor / actuator|Hybrid inverter / converter|
Fuel injector set / fuel rail|Valve cover|Steering column tilt / telescope motor|Convertible top linkage motor|Convertible top hydraulic pump|
Soft top door surround / header|Active steering control module|Transmission servo module (ISM)|Hybrid DC/DC converter|Hybrid battery ECU / voltage sensor|
Hybrid battery cooling fan|Hydraulic cooling fan assembly|Dash pad|Shifter cable / linkage|Brake master cylinder / booster`;
  const table = new Map();
  const add = (names, time) => names.split('|').forEach(name => table.set(name.trim().toLowerCase(), time));
  add(QUICK, 'quick');
  add(HEAVY, 'heavy');

  // Different listings of one physical part count once in a car's best five.
  const FAMILY = {
    'headlight': 'headlight', 'hid / xenon headlight': 'headlight', 'halogen headlight': 'headlight',
    'radio / display': 'radio', 'navigation radio / display': 'radio',
    'automatic shifter assembly': 'shifter', 'manual shifter assembly': 'shifter', 'shifter assembly': 'shifter',
    'engine computer (ecu / ecm / pcm)': 'ecu', 'engine computer + key / immobilizer set': 'ecu',
    'abs hydraulic assembly': 'abs', 'abs module': 'abs',
    'grille': 'grille', 'mesh / custom grille': 'grille',
    'door handle': 'door handle', 'three-plug exterior door handle': 'door handle',
    'wiper motor': 'wiper motor', 'wiper motor & linkage assembly': 'wiper motor'
  };
  const key = part => String(part.name || '').trim().toLowerCase();

  window.PLPullTime = {
    labels: {quick: 'Quick · 5–15 min', moderate: 'Moderate · 15–40 min', heavy: 'Heavy · 45+ min'},
    of(part) {
      // Every seeded part was stored as "moderate", so that value alone means "not set".
      if (part.pullTimeSet && this.labels[part.pullTime]) return part.pullTime;
      if (part.pullTime === 'quick' || part.pullTime === 'heavy') return part.pullTime;
      return table.get(key(part)) || 'moderate';
    },
    family: part => FAMILY[key(part)] || key(part),
    names: () => [...table.keys()]
  };
})();
