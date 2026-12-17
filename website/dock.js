window.UNDA_DOCK = {
  "units": "mm",
  "datum": "Outside looking at the rear. X from left, Z from bottom.",
  "pitch": 110,
  "deskStep": 47.65,
  "rackStep": 44.45,
  "pad": 3.45,
  "caseHeight": 44.2,
  "post": 26,
  "postZ": 8.5,
  "span": 61.6,
  "height": 39.6,
  "depth": 18,
  "portX": 17,
  "portWidth": 10.8,
  "portHeight": 21.6,
  "bodyDepth": 15,
  "originZ": 22.1,
  "slotCount": 16,
  "panels": {
    "Player": [
      92,
      126
    ],
    "Meter": [
      92
    ],
    "Core": [
      92
    ],
    "Amp": [
      126
    ],
    "Power": [
      92,
      126
    ]
  },
  "external": {
    "Core": [
      [
        "usb",
        30,
        "USB-C"
      ]
    ],
    "Amp": [
      [
        "pos",
        28,
        "L  +"
      ],
      [
        "neg",
        47,
        "L  −"
      ],
      [
        "neg",
        171,
        "R  −"
      ],
      [
        "pos",
        190,
        "R  +"
      ]
    ],
    "Power": [
      [
        "supply",
        154,
        "12 V IN"
      ]
    ]
  },
  "stack": [
    [
      "Player",
      0,
      4
    ],
    [
      "Scope",
      0,
      3
    ],
    [
      "VU",
      110,
      3
    ],
    [
      "Core",
      0,
      2
    ],
    [
      "Spectrum",
      110,
      2
    ],
    [
      "Amp",
      0,
      1
    ],
    [
      "Power",
      0,
      0
    ]
  ],
  "dockMap": {
    "Player": "engine and transport jumper",
    "Scope": "fixed stereo 3",
    "VU": "fixed stereo 1",
    "Core": "stereo source, fixed meter path and variable pre-out",
    "Spectrum": "fixed stereo 2",
    "Amp": "separate supply pair and variable stereo",
    "Power": "five supply pairs and a separate Amp pair"
  }
};
