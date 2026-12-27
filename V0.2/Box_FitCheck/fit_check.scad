// Verifica ingombro PCB V0.2 nel box V0.1 (STL originali, non modificati). mode: "clash" | "view" | "headroom"
mode = "clash"; z_test = 0;
floor_h = 3.5; boss_h = 5; body_h = 27;
pcb_z = floor_h + boss_h;
module base() import("../../V0.1/Box/LTS_LED_Box_Base.stl");
module lid() translate([0,0,body_h]) import("../../V0.1/Box/LTS_LED_Box_Coperchio.stl");
module pcb() translate([0,0,pcb_z + 0.01 + z_test]) import("PCB_V02.stl");
if (mode == "clash") intersection() { union() { base(); lid(); } pcb(); }
if (mode == "view") { color("#343940") base(); color("#2f7d4f") pcb(); }
