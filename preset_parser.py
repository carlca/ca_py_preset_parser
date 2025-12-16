#!/usr/bin/env python3
import sys
from os.path import dirname, join
from presetparser import PresetParser


def main():
   args = sys.argv
   if len(args) < 2:
      print("Usage: python preset_parser.py <preset file>")
      return

   app_dir = dirname(args[0])
   filename = join(app_dir, args[1])
   pp = PresetParser()
   pp.debug = False
   pp.process_preset(filename)
   print()


if __name__ == "__main__":
   main()
