"""The dusk sky as an equirect image, painted from formulas (no photo)."""
from mundo import *
def dusk(az, k=1.):
    w, h = 2048, 1024; u = (np.arange(w) + .5) / w; v = (np.arange(h) + .5) / h; U, Vv = np.meshgrid(u, v); el = (Vv - .5) * 180
    a = (.5 - U) * 360; da = (a - az + 180) % 360 - 180; e = np.maximum(el, 0); C = lambda *c: np.array(c, 'f')[None, None]
    t = smooth(e, 0, 30)[..., None]; base = C(.040, .068, .150) * (1 - t) + C(.007, .013, .042) * t
    g = lambda ce, s, wd: (np.exp(-np.maximum(e - ce, 0) / s) * np.exp(-(da / wd) ** 2))[..., None]
    x = np.cos(np.radians(a)) * 3; y = np.sin(np.radians(a)) * 3
    st = np.clip(ridged(x * 1.3 + el * .05, y * 1.3 + el * .30, 6, 90) - .42, 0, 1) * smooth(e, 1.2, 5) * (1 - smooth(e, 12, 24))
    im = base + C(3.8, .92, .09) * g(.4, 1.9, 46) + C(.20, .085, .075) * g(1, 4.6, 70) + C(.050, .055, .11) * g(2, 11, 110) + C(.55, .20, .13) * (st * np.exp(-(da / 60) ** 2) * np.exp(-e / 8))[..., None] * 1.5
    b = bpy.data.images.new('dusk', w, h, alpha=False, float_buffer=True); b.colorspace_settings.name = 'Linear Rec.709' if 'Linear Rec.709' in [i.identifier for i in b.colorspace_settings.bl_rna.properties['name'].enum_items] else 'Non-Color'
    b.pixels.foreach_set(np.concatenate([im * k, np.ones((h, w, 1))], -1).astype('f').ravel()); b.update(); return b
