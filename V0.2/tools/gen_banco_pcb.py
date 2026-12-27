"""PCB banco 80x50, fori 70x40 come box V0.1. Coordinate relative allo spigolo scheda."""
import sys, xml.etree.ElementTree as ET
import pcbnew
from pcbnew import FromMM as mm, F_Cu, B_Cu
net_xml, out = sys.argv[1:3]
OX, OY = 100, 60
pt = lambda x, y: pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))
b = pcbnew.NewBoard(out)
ds = b.GetDesignSettings()
ds.SetCopperLayerCount(2); ds.m_CopperEdgeClearance = mm(0.5); ds.m_TrackMinWidth = mm(0.2)
root = ET.parse(net_xml).getroot()
nets, pads = {}, {}
for n in root.iter('net'):
    ni = pcbnew.NETINFO_ITEM(b, n.get('name')); b.Add(ni); nets[n.get('name').lstrip('/')] = ni
    for a in n.iter('node'):
        pads[a.get('ref'), a.get('pin')] = ni
POS = dict(J1=(8, 19, 270), F1=(20, 19, 0), D1=(29, 23.5, 270), R1=(40, 19, 0), J2=(72, 19, 90), J4=(38.73, 13.6, 90),
           U1=(40, 8, 180), U2=(40, 30, 0), C1=(32.5, 7.4, 180), C2=(28.5, 7.4, 180), C6=(46.5, 30.6, 0),
           R2=(32, 38, 90), C3=(35, 38, 90), R3=(38.5, 38, 90), C4=(41.5, 38, 90), R4=(50, 34, 90), R5=(47, 38, 90), C5=(50, 38.8, 90),
           J3=(33.65, 45.5, 90))
fps = {}
def load(fpid, ref):
    lib, name = fpid.split(':')
    f = pcbnew.FootprintLoad(f'/usr/share/kicad/footprints/{lib}.pretty', name)
    f.SetFPID(pcbnew.LIB_ID(lib, name)); f.SetReference(ref); b.Add(f); fps[ref] = f
    return f
for c in root.iter('comp'):
    ref = c.get('ref'); f = load(c.find('footprint').text, ref)
    f.SetValue(c.find('value').text)
    f.SetPath(pcbnew.KIID_PATH(c.find('sheetpath').get('tstamps') + c.find('tstamps').text.split()[0]))
    for fld in c.iter('field'):
        if fld.get('name') in ('MPN', 'Spec') and fld.text:
            f.SetField(fld.get('name'), fld.text); f.GetField(fld.get('name')).SetVisible(False); f.GetField(fld.get('name')).SetLayer(pcbnew.F_Fab)
    x, y, r = POS[ref]; f.SetPosition(pt(x, y)); f.SetOrientationDegrees(r)
    for p in f.Pads():
        p.SetNet(pads[ref, p.GetNumber()])
    f.Reference().SetTextSize(pcbnew.VECTOR2I(mm(.8), mm(.8))); f.Reference().SetTextThickness(mm(.13))
for i, (x, y) in enumerate(((5, 5), (75, 5), (5, 45), (75, 45)), 1):
    f = load('MountingHole:MountingHole_3.2mm_M3', f'H{i}'); f.SetPosition(pt(x, y))
    f.SetBoardOnly(True); f.SetExcludedFromBOM(True); f.SetExcludedFromPosFiles(True); f.Reference().SetVisible(False)

def P(ref, pad):
    q = next(p for p in fps[ref].Pads() if p.GetNumber() == str(pad)).GetPosition()
    return pcbnew.ToMM(q.x) - OX, pcbnew.ToMM(q.y) - OY
def tr(net, w, layer, *pts):
    pts = [P(*p) if isinstance(p[0], str) else p for p in pts]
    for a, c in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(pt(*a)); t.SetEnd(pt(*c)); t.SetWidth(mm(w)); t.SetLayer(layer); t.SetNet(nets[net]); b.Add(t)
def via(net, x, y, d=.7, h=.35):
    v = pcbnew.PCB_VIA(b); v.SetPosition(pt(x, y)); v.SetWidth(mm(d)); v.SetDrill(mm(h)); v.SetNet(nets[net]); b.Add(v)
def zone(net, layer, pts, prio=0, solid=False):
    z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(nets[net]); z.SetAssignedPriority(prio)
    z.SetLocalClearance(mm(.3)); z.SetMinThickness(mm(.25)); z.SetThermalReliefGap(mm(.3)); z.SetThermalReliefSpokeWidth(mm(.6))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL)
    o = z.Outline(); o.NewOutline()
    for q in pts: o.Append(pt(*q))
    b.Add(z)
rect = lambda x0, y0, x1, y1: ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
exec(open(__file__.replace('gen_banco_pcb', 'route_banco')).read())

for a, c in (((0, 0), (80, 0)), ((80, 0), (80, 50)), ((80, 50), (0, 50)), ((0, 50), (0, 0))):
    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT); s.SetStart(pt(*a)); s.SetEnd(pt(*c)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(.1)); b.Add(s)
def text(x, y, t, h=1.0, layer=pcbnew.F_SilkS, just=0):
    q = pcbnew.PCB_TEXT(b); q.SetText(t); q.SetPosition(pt(x, y)); q.SetLayer(layer); q.SetTextSize(pcbnew.VECTOR2I(mm(h), mm(h))); q.SetTextThickness(mm(h * .15))
    q.SetHorizJustify(just); q.SetMirrored(layer == pcbnew.B_SilkS); b.Add(q)
for t in TEXTS: text(*t)
for r, (x, y) in REFS.items(): fps[r].Reference().SetPosition(pt(x, y)); fps[r].Reference().SetTextAngleDegrees(0)
tb = b.GetTitleBlock(); tb.SetTitle('LTS LED CONTROL 24V - BANCO 1CH'); tb.SetRevision('0.2'); tb.SetDate('2026-12-27'); tb.SetComment(0, 'NON PER USO STRADALE - NON FABBRICARE')
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(out, b)
