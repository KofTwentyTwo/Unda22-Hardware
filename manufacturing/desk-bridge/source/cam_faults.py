"""Exercise the plot checker with invalid in-memory plots under the CAD environment."""

import unittest
import warnings

from gerbonara import LayerStack
from gerbonara.graphic_objects import Line
from verify_cam import FOLDER, validate_primitives


class PlotTests(unittest.TestCase):
   """Reject stray mask and stencil objects and clear copper without altering files."""

   def test_plot_faults(self) -> None:
      """Use a real plotted line for the unexpected non-flash object."""
      with warnings.catch_warnings():
         warnings.filterwarnings("ignore", message=".*G90 header statement found after end of header.*")
         stack = LayerStack.open(FOLDER / "fabrication")
         list(stack.drill_layers)
      validate_primitives(stack)
      line = next(o for o in stack["top", "copper"].objects if isinstance(o, Line))
      for key in [("top", "paste"), ("top", "mask"), ("bottom", "mask")]:
         layer = stack[key]
         layer.objects.append(line)
         with self.subTest(key=key), self.assertRaisesRegex(ValueError, "Unexpected object"):
            validate_primitives(stack)
         layer.objects.pop()
      line.polarity_dark = False
      with self.assertRaisesRegex(ValueError, "polarity on top copper"):
         validate_primitives(stack)


if __name__ == "__main__":
   unittest.main()
