// LTS LED Control 24V - V0.1 Mechanical fit model (NOT waterproof certified).
// Dimensions in mm. Target PCB 80 x 50 with four M3 mounting positions.
$fn = 72;
part = "base"; // [base,lid,assembly]
outer_x=108; outer_y=78; radius=5;
body_h=27; lid_h=4; floor_h=3.5;
cavity_x=90; cavity_y=60; cavity_r=3;
board_x=80; board_y=50;
boss_x=35; boss_y=20; boss_h=5; boss_d=7.5;
screw_x=49.5; screw_y=34.5; screw_pilot_d=2.6; screw_depth=8;
clear_d=3.5;
gasket_outer_x=97.4; gasket_outer_y=67.4; gasket_outer_r=6.0;
gasket_inner_x=91; gasket_inner_y=61; gasket_inner_r=2.8;
gasket_depth=1.8; // trial 2.4mm cord, validate seal/compression in chosen material
ear_x=15; ear_y=24; ear_h=5; ear_center_x=58.0; ear_radius=5;
slot_center_x=60; slot_span=3; slot_d=5.5;
eps=0.05;

module rr(w,h,r){offset(r=r) square([w-2*r,h-2*r],center=true);}
module rp(w,h,r,z,hgt){translate([0,0,z])linear_extrude(hgt)rr(w,h,r);}
module ear(s){translate([s*ear_center_x,0,0])linear_extrude(ear_h)rr(ear_x,ear_y,ear_radius);}
module slot(s){translate([s*slot_center_x,0,-eps])hull(){translate([-slot_span/2,0,0])cylinder(h=ear_h+2*eps,d=slot_d);translate([slot_span/2,0,0])cylinder(h=ear_h+2*eps,d=slot_d);}}
module gasket_ring(){
 translate([0,0,body_h-gasket_depth])
 linear_extrude(gasket_depth+eps)
 difference(){rr(gasket_outer_x,gasket_outer_y,gasket_outer_r);rr(gasket_inner_x,gasket_inner_y,gasket_inner_r);}
}
module base(){
 difference(){
  union(){
   difference(){rp(outer_x,outer_y,radius,0,body_h);rp(cavity_x,cavity_y,cavity_r,floor_h,body_h-floor_h+eps);}
   for(s=[-1,1])ear(s);
   for(x=[-boss_x,boss_x],y=[-boss_y,boss_y])
    translate([x,y,floor_h-eps])cylinder(h=boss_h+eps,d=boss_d);
  }
  // Lid screws terminate inside the flange; they do not penetrate the cavity or the bottom.
  for(x=[-screw_x,screw_x],y=[-screw_y,screw_y])
   translate([x,y,body_h-screw_depth])cylinder(h=screw_depth+eps,d=screw_pilot_d);
  // Blind M3 pilot holes for PCB support. Drill/tap only after material selection.
  for(x=[-boss_x,boss_x],y=[-boss_y,boss_y])
   translate([x,y,floor_h+0.6])cylinder(h=boss_h-0.6+eps,d=screw_pilot_d);
  gasket_ring();
  for(s=[-1,1])slot(s);
 }
}
module lid(){
 difference(){
  rp(outer_x,outer_y,radius,0,lid_h);
  for(x=[-screw_x,screw_x],y=[-screw_y,screw_y])
   translate([x,y,-eps])cylinder(h=lid_h+2*eps,d=clear_d);
 }
}
if(part=="base")base();
if(part=="lid")lid();
// Assembly view only; separate pieces are both printable.
if(part=="assembly"){color("#343940")base();color("#4f565e")translate([0,0,body_h+4])lid();}
