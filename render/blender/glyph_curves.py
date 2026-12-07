"""تحويل مخططات الحروف إلى منحنيات Blender قابلة للبثق مع bevel حقيقي."""
import bpy

def glyph_object(name, contours, extrude=0.015, bevel=0.004, resolution_u=12):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.extrude = extrude
    cu.bevel_depth = bevel
    cu.bevel_resolution = 3
    cu.resolution_u = resolution_u
    cu.fill_mode = 'FULL'
    for contour in contours:
        if not contour: continue
        sp = cu.splines.new('BEZIER')
        n = len(contour)
        sp.bezier_points.add(max(0, n-1))
        p0 = contour[-1][2]
        bp0 = sp.bezier_points[0]
        bp0.co = (p0[0], p0[1], 0)
        bp0.handle_right = (contour[0][0][0], contour[0][0][1], 0)
        bp0.handle_left  = (2*p0[0]-contour[0][0][0], 2*p0[1]-contour[0][0][1], 0)
        bp0.handle_left_type = bp0.handle_right_type = 'FREE'
        for i, (c1, c2, p3) in enumerate(contour):
            b = sp.bezier_points[i+1] if i+1 < n else sp.bezier_points[0]
            b.co = (p3[0], p3[1], 0)
            b.handle_left  = (c2[0], c2[1], 0)
            b.handle_right = (2*p3[0]-c1[0], 2*p3[1]-c1[1], 0)
            b.handle_left_type = b.handle_right_type = 'FREE'
        sp.use_cyclic_u = True
    ob = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(ob)
    return ob
