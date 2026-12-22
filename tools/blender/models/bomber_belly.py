"""The bomber down on its belly, left (+X) wing broken off behind the inner pod."""
import bomber
VIEWS = [((20, 2.6, 27), (2, 2.4, 5), 52), ((-17, 4, -31), (0, 3.2, -5), 52), ((15, 1.8, 11), (9.5, 2.4, 1), 60), ((7, 1.8, 24), (0, 2.2, 15), 50)]
def make(lod): return bomber.make(lod, belly=True, cut=11.2)
