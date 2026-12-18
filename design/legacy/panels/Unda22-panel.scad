// Unda22  |  Faceplate fit study 01
// Units in mm. Choose 1 or 2. Blank sizing model without hardware features.
bays = 1;
thickness = 2;
radius = 1.4;
pitch = 110;
width = bays*pitch - 2;
height = 41;
assert(bays==1 || bays==2);
assert(thickness>0 && radius>0 && radius<height/2);
linear_extrude(height=thickness)
    hull() for(x=[radius,width-radius],y=[radius,height-radius])
        translate([x,y]) circle(r=radius,$fn=64);
