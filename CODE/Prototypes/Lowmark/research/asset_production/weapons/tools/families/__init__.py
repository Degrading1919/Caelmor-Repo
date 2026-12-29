# One module per family. Each draws its own shapes; common.py holds only measuring and small helpers.
import importlib
ITEMS = []
for n in ('dawnmetal', 'skirl', 'deepwrought', 'stillsilver', 'hollowglass'): ITEMS += importlib.import_module('families.' + n).ITEMS
