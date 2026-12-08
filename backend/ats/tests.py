"""业务应用的基础测试占位。"""
from django.test import SimpleTestCase


class SanityTest(SimpleTestCase):
    """保证测试框架可正常发现本应用"""

    def test_importable(self):
        import ats
        self.assertIsNotNone(ats)
