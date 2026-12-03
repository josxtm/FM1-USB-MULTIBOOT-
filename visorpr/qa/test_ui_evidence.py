import unittest
import xml.etree.ElementTree as ET
from ui_evidence import APP, matching_text, png_rows, single_png_preview, same_bounds, launcher_anr_close_bounds, immersive_notice_bounds


def node(text='', desc='', package=APP):
    return ET.Element('node', {'package': package, 'text': text, 'content-desc': desc})


class UiEvidenceTest(unittest.TestCase):
    def test_preview_requires_both_evidence_types(self):
        row = node('Adjunto 1 · image/png · 42 KiB')
        preview = node(desc='Vista previa de imagen')
        self.assertTrue(single_png_preview([row,preview]))
        self.assertFalse(single_png_preview([row]))
        self.assertFalse(single_png_preview([preview]))
        self.assertFalse(single_png_preview([row,preview,preview]))

    def test_rejects_other_package_and_duplicate_rows(self):
        row = node('Adjunto 1 · image/png · 0 KiB')
        preview = node(desc='Vista previa de imagen')
        self.assertEqual(png_rows([row,node('Adjunto 2 · image/png · 9 KiB',package='other')]),[(1,0)])
        self.assertFalse(single_png_preview([row,row,preview]))
        self.assertFalse(single_png_preview([row,node(desc='Vista previa de imagen',package='other')]))

    def test_text_matches_exact_line_and_package(self):
        valid = node('GOD-TEST-001:analyzer')
        self.assertEqual(matching_text([valid,node('GOD-TEST-001:analyzer extra'),node('GOD-TEST-001:analyzer',package='other')],'GOD-TEST-001:analyzer'),[valid])

    def test_layout_requires_same_ids_and_complete_bounds(self):
        a={'a':(1,2,100,44),'b':(10,20,110,64)}
        b={'a':(2,2,101,44),'b':(10,20,110,64)}
        self.assertTrue(same_bounds(a,b))
        self.assertFalse(same_bounds(a,{'a':a['a']}))
        self.assertFalse(same_bounds(a,{'a':(1,2,100),'b':a['b']}))
        self.assertFalse(same_bounds(a,{'a':(9,2,100,44),'b':a['b']}))
        self.assertFalse(same_bounds({},{}))

    def test_launcher_recovery_is_specific_and_fail_closed(self):
        title = ET.Element('node', {'package':'android', 'resource-id':'android:id/alertTitle',
                                    'text':"Pixel Launcher isn't responding"})
        close = ET.Element('node', {'package':'android', 'resource-id':'android:id/aerr_close',
                                    'clickable':'true', 'enabled':'true', 'bounds':'[70,1044][1010,1170]'})
        self.assertEqual(launcher_anr_close_bounds([title, close]), (70,1044,1010,1170))
        self.assertIsNone(launcher_anr_close_bounds([close]))
        self.assertIsNone(launcher_anr_close_bounds([title, close, close]))
        title.set('text', "VisorPR isn't responding")
        self.assertIsNone(launcher_anr_close_bounds([title, close]))
        title.set('text', "Pixel Launcher isn't responding")
        title.set('package', APP)
        self.assertIsNone(launcher_anr_close_bounds([title, close]))
        title.set('package', 'android')
        close.set('bounds', '[70,1044][70,1170]')
        self.assertIsNone(launcher_anr_close_bounds([title, close]))

    def test_immersive_notice_is_specific(self):
        title = ET.Element('node', {'package':'android', 'resource-id':'android:id/immersive_cling_title',
                                    'text':'Viewing full screen'})
        desc = ET.Element('node', {'package':'android', 'resource-id':'android:id/immersive_cling_description',
                                   'text':'To exit, swipe down from the top of your screen'})
        ok = ET.Element('node', {'package':'android', 'resource-id':'android:id/ok',
                                 'text':'Got it', 'clickable':'true', 'enabled':'true',
                                 'bounds':'[805,166][876,214]'})
        self.assertEqual((805,166,876,214), immersive_notice_bounds([title,desc,ok]))
        self.assertIsNone(immersive_notice_bounds([ok]))
        self.assertIsNone(immersive_notice_bounds([title,ok]))
        self.assertIsNone(immersive_notice_bounds([title,desc,ok,ok]))
        ok.set('package',APP)
        self.assertIsNone(immersive_notice_bounds([title,desc,ok]))
        ok.set('package','android')
        ok.set('enabled','false')
        self.assertIsNone(immersive_notice_bounds([title,desc,ok]))
