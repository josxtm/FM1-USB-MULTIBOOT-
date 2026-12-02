import unittest
from xml.etree.ElementTree import Element
from paired_ui_geometry import APP, VIEWPORT_ID, PANEL_ID, graph_geometry, verify_path


def node(bounds, desc='', rid='', package=APP):
    return Element('node', {'package':package,'resource-id':rid,'content-desc':desc,'bounds':bounds})


def scene(opened=False):
    nodes=[node('[0,0][800,400]',rid=VIEWPORT_ID),node('[20,20][128,64]','Nodo FM1 a'),node('[420,20][528,64]','Nodo FM1 b')]
    if opened:
        nodes += [node('[0,100][300,400]',rid=PANEL_ID),node('[200,100][250,140]','Cerrar Feedback')]
    return nodes


class GeometryEvidenceTest(unittest.TestCase):
    def test_explicit_bounds_and_unobstructed_drag(self):
        a=graph_geometry(scene(), 'closed', 2)
        b=graph_geometry(scene(True), 'open', 2)
        self.assertEqual(a['nodes'],b['nodes'])
        self.assertEqual(verify_path(a,'Nodo FM1 b',(0,100)),verify_path(b,'Nodo FM1 b',(0,100)))

    def test_panel_collision_rejected(self):
        with self.assertRaises(ValueError):
            verify_path(graph_geometry(scene(True),'open',2),'Nodo FM1 a',(0,100))

    def test_missing_or_duplicate_tags_rejected(self):
        for rows,state in [(scene()[1:],'closed'),(scene()+[scene()[0]],'closed'),(scene(),'open'),(scene(True),'closed')]:
            with self.subTest(state=state),self.assertRaises(ValueError): graph_geometry(rows,state,2)

    def test_missing_or_duplicate_node_rejected(self):
        for rows in [scene()[:-1],scene()+[scene()[1]]]:
            with self.assertRaises(ValueError): graph_geometry(rows,'closed',2)

    def test_minimized_panel_not_accepted(self):
        with self.assertRaises(ValueError): graph_geometry(scene(True)[:-1],'open',2)

    def test_foreign_window_tag_ignored(self):
        rows=scene()+[node('[0,0][800,400]',rid=PANEL_ID,package='android')]
        self.assertIsNone(graph_geometry(rows,'closed',2)['panel'])

    def test_outside_and_collision_rejected(self):
        a=graph_geometry(scene(),'closed',2)
        for delta in [(0,-30),(400,0),(0,0),(20,20)]:
            with self.subTest(delta=delta),self.assertRaises(ValueError): verify_path(a,'Nodo FM1 a',delta)

    def test_clipped_or_invalid_node_rejected(self):
        for bad in ['[790,20][850,60]','[20,20][20,60]','missing']:
            rows=scene();rows[1].set('bounds',bad)
            with self.subTest(bad=bad),self.assertRaises(ValueError): graph_geometry(rows,'closed',2)
