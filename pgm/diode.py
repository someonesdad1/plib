'''

Todo
    - Consider using num instances for the actual data; though a little more verbose,
      this allows use of units and uncertainty.
    - Fill out the Manpage() data.
    - Switch to encapsulating both forward and reverse data.  The Diode object should be
      initializable from either a tuple of V/i tuples or a datafile containing
      experimental data.
    - The screen printout should include optional color coding for currents:  e.g. lav: μA,
      wht: mA, red: A.  Voltages:  pnk: μV, cyn: mV, wht: V
    - The printed data should be easy to read, but a -v option should include an
      estimate of standard deviation, showing the dispersion of measured values.  For
      convenience, this can be expressed in a notation like 706(32) analogous to
      uncertainty, but it will always mean a measured standard deviation.
    - The data files can contain notes that can explain the sample size and deviations.

Output useful information about diodes.
        
'''
if 1:  # Header
    if 1:   # Standard imports
        import collections
        import getopt
        import os
        import pathlib
        import re
        import sys
    if 1:   # Custom imports
        import scipy
        import columnize
        import dpstr
        import dptypes
        import f
        import termtables as tt
        import trm
        import wrap
        if 0:
            import debug
            debug.SetDebugger()
    if 1:   # Core file gist information
        __gist__      = "Output voltage/current data for popular diodes"
        __copyright__ = "Copyright © 2026 Don Peterson"
        __license__   = "MIT License (see /plib/_lic.mit)"
        __test__      = "notest"
        __category__  = "elec"
        __todo__      = ''' '''
    if 1:   # Import symbols
        Path = pathlib.Path
        defaultdict = collections.defaultdict
        deque = collections.deque
        namedtuple = collections.namedtuple
        #
        Columnize = columnize.Columnize
        dedent = wrap.dedent
        flt = f.flt
    if 1:   # Global variables
        t = trm.Trm()
        g = dptypes.Constant()
        g.dbg = False
if 1:   # Utility
    def GetScreen():
        'Return (LINES, COLUMNS)'
        return (
            int(os.environ.get("LINES", "50")),
            int(os.environ.get("COLUMNS", "80")) - 1,
        )
    def GetColors():
        t.dbg = "lil"
        t.err = "redl"
    def Dbg(*p, **kw):
        if not hasattr(Dbg, "file"):
            Dbg.file = sys.stdout
        if g.dbg:
            print(f"{t.dbg}", end="", file=Dbg.file)
            k = kw.copy()
            k["file"] = Dbg.file
            print(*p, **k)
            print(f"{t.n}", end="", file=Dbg.file)
    def Warning(*msg, **kw):
        print(*msg, file=sys.stderr)
    def Error(*msg, status=1):
        Warning(f"{t.err}", end="")
        Warning(*msg)
        Warning(f"{t.n}")
        exit(status)
    def Manpage():
        print(dedent(f'''

        This is the manpage and will include a description of interpretation and use of
        the data.

        '''))
    def Usage(status=1):
        print(dedent(f'''
        Usage:  {sys.argv[0]} [options] [i_mA_1 [i_mA_2...]]
          Print the corresponding voltage for the 1N4148 diode for the given currents in
          mA.
        Options:
            -4      Use 1N4004 diode
            -c      Use color coding for voltage and current units
            -H      Print manpage
            -n n    Number of significant digits [{d["-n"]}]
            -t      Print a table of voltage & current values
            -v      Interpret the arguments as voltages; print the currents
        '''))
        exit(status)
    def ParseCommandLine(d):
        d["-4"] = False  # Use 1N4004 diode
        d["-n"] = 3      # Number of significant digits
        d["-t"] = False  # Print a table
        d["-v"] = False  # Interpret arguments as voltages
        try:
            opts, args = getopt.getopt(sys.argv[1:], "4Hhn:tv")
        except getopt.GetoptError as e:
            print(str(e))
            exit(1)
        if len(sys.argv) < 2:
            #Usage()
            print("Diode = 1N4148")
            PrintTable(d["-v"])
        for o, a in opts:
            if o[1] in list("4tv"):
                d[o] = not d[o]
            elif o == "-H":
                Manpage()
                exit(0)
            elif o == "-n":
                try:
                    d[o] = int(a)
                    if not (1 <= d[o] <= 15):
                        raise ValueError()
                except Exception:
                    Error(f"{o!r} option must be an int between 1 and 15")
            elif o == "-h":
                Usage(status=0)
        GetColors()
        g.W, g.L = GetScreen()
        return args
if 1:   # Classes
    # Original Diode class
    class oDiode:
        def __init__(self, V_mV, i_mA, name):
            self.V_mV = V_mV
            self.i_mA = i_mA
            self.name = name
            self.V_vs_i = scipy.interpolate.interp1d(self.i_mA, self.V_mV)
            self.i_vs_V = scipy.interpolate.interp1d(self.V_mV, self.i_mA)
        def V(self, i_mA):
            return flt(self.V_vs_i(i_mA))
        def i(self, V_mV):
            return flt(self.i_vs_V(V_mV))
        def Table(self, voltage=False):
            'Print a table; if voltage is true, print i(V) else V(i)'
            if voltage:
                o = [["mV", "mA", "Ω"]]
                if self.name == "1N4148":
                    start = 400
                elif self.name == "1N4004":
                    start = 550
                stop = int(self.V_mV[-1])
                for V_mV in range(start, stop, 10):
                    try:
                        i_mA = self.i(V_mV)
                        o.append([f"{V_mV:3d}", f"{i_mA}", f"{V_mV/i_mA}"])
                        #print(f"  {V_mV:3d}    {i_mA}")
                    except Exception:
                        continue
            else:
                o = [["mA", "mV", "Ω"]]
                start, stop = int(self.i_mA[0]), int(self.i_mA[-1])
                # Microamp data (convert to mA)
                μA = [flt(i/1000) for i in (10, 20, 50, 100, 200, 500, 1000, 2000, 3000,
                    4000, 5000, 6000, 7000, 8000, 9000)]
                for i_mA in μA:
                    try:
                        V_mV = self.V(i_mA)
                        #print(f"  {i_mA}    {V_mV}")
                        o.append([f"{i_mA}", f"{V_mV}", f"{V_mV/i_mA}"])
                    except Exception:
                        continue
                for i_mA in range(start, stop, 10):
                    try:
                        V_mV = self.V(i_mA)
                        #print(f"  {i_mA:3d}    {V_mV}")
                        o.append([f"{i_mA:3d}", f"{V_mV}", f"{V_mV/i_mA}"])
                    except Exception:
                        continue
            tt.print(o, style=" "*15, alignment="c"*3)
    # New diode class that handles forward and reverse i(V)
    class Diode:
        def __init__(self, name, forward_i_vs_V, reverse_i_vs_V, file=None, notes=None):
            '''Encapsulates voltage and current data for a diode.  Arguments are

            forward_i_vs_V      A tuple of (seq(current_A), seq(voltage_V)) or None
            reverse_i_vs_V      A tuple of (seq(current_A), seq(voltage_V)) or None
            file                Name of a text file of data
            notes               An optional string of information describing the data

            The tuples contain sequences, usually tuples or lists.  These data are put
            into internal structures that then let you interpolate to get the desired
            voltage for a current or desired current for voltage.  The intent is to
            cover essentially the whole reasonable range of operation of the device.

            The file's data format is (.x denotes a keyword and will start a new section
            if appropriate.

                .name "Diode's name string"
                .temperature T     # In °C (optional, 25 °C if not given)
                # You can put comments in like this (the whole line is ignored)
                # Current in A and voltage in V pairs separated by whitespace
                .forward     # Current in A and voltage in V pairs separated by whitespace
                    i  V        # Comments here ignored too, as are blank lines
                    i  V
                    ...
                .reverse
                    i  V
                    i  V
                    ...
                .notes
                Notes on experimental data

            The .notes section is optional; if present, its contents are put in the
            .notes attribute.  If you give a file argument, then any notes keyword is
            ignored.

            A typical .notes section can contain date of measurements, instrument models
            and serial numbers used, room temperature, procedures, etc.
            '''
            self.V_mV = V_mV
            self.i_mA = i_mA
            self.name = name
            self.V_vs_i = scipy.interpolate.interp1d(self.i_mA, self.V_mV)
            self.i_vs_V = scipy.interpolate.interp1d(self.V_mV, self.i_mA)
        def V(self, i_A, reverse=False):
            '''Return the voltage in V for the given current in A.  If reverse is True,
            then the current is the reverse current.
            '''
            return flt(self.V_vs_i(i_mA))
        def i(self, V_V, reverse=False):
            '''Return the current in A for the given voltage in V.  If reverse is True,
            then the current returned is the the reverse current for the applied
            voltage.
            '''
            return flt(self.i_vs_V(V_mV))
        def Table(self, voltage=False):
            'Print a table; if voltage is true, print i(V) else V(i)'
            # ∞∞ Span the whole range of interest and use color coding for units if -c
            # is True.
            if voltage:
                o = [["mV", "mA", "Ω"]]
                if self.name == "1N4148":
                    start = 400
                elif self.name == "1N4004":
                    start = 550
                stop = int(self.V_mV[-1])
                for V_mV in range(start, stop, 10):
                    try:
                        i_mA = self.i(V_mV)
                        o.append([f"{V_mV:3d}", f"{i_mA}", f"{V_mV/i_mA}"])
                        #print(f"  {V_mV:3d}    {i_mA}")
                    except Exception:
                        continue
            else:
                o = [["mA", "mV", "Ω"]]
                start, stop = int(self.i_mA[0]), int(self.i_mA[-1])
                # Microamp data (convert to mA)
                μA = [flt(i/1000) for i in (10, 20, 50, 100, 200, 500, 1000, 2000, 3000,
                    4000, 5000, 6000, 7000, 8000, 9000)]
                for i_mA in μA:
                    try:
                        V_mV = self.V(i_mA)
                        #print(f"  {i_mA}    {V_mV}")
                        o.append([f"{i_mA}", f"{V_mV}", f"{V_mV/i_mA}"])
                    except Exception:
                        continue
                for i_mA in range(start, stop, 10):
                    try:
                        V_mV = self.V(i_mA)
                        #print(f"  {i_mA:3d}    {V_mV}")
                        o.append([f"{i_mA:3d}", f"{V_mV}", f"{V_mV/i_mA}"])
                    except Exception:
                        continue
            tt.print(o, style=" "*15, alignment="c"*3)
if 1:   # 1N4148 data
    # This is one of the most common and important small signal diodes.  I've taken the
    # data from the graphs on page 2 in the Fairchild Jan 2007 datasheet and the numbers
    # are for 25 °C.  Voltages are in mV and current is in μA.
    #
    # Maximum ratings 
    #   Maximum repetitive reverse voltage = 100 V
    #   Average rectified forward current = 200 mA
    #   DC forward current = 300 mA
    #   Recurrent peak forward current = 400 mA
    #   Non-repetitive peak forward current 
    #       1s pulse = 1 A
    #       1 μs pulse = 4 A
    #   Operating junction temperature = 175 °C
    # Characteristics at 25 °C
    #   Forward voltage @ 5 mA:  0.62 to 0.72
    #   Forward voltage @ 10 mA: 1.0 V max
    #   Reverse leakage:  25 nA @ 20 V; 50 μA @ 20 V and 150 °C
    #
    # Reverse current:  semilog plot, points are [voltage, current]
    # The reverse current approximately doubles for every 10 K increase in temperature
    #   Fig 2: V and nA
    #       10, 15
    #       20, 18
    #       30, 20
    #       40, 23
    #       50, 26
    #       60, 31.5
    #       70, 41
    #       80, 52.5
    #       90, 76
    #       100, 113
    #   Fig 1: V and μA
    #       135, 1
    #       141, 10
    #       152, 100
    #
    # Forward current:  semilog plot, points are [voltage, current]
    #   Fig 3: mV and μA
    #       249.5, 1
    #       357.5, 10
    #       500, 100
    #   Fig 4: mV and mA
    #       500, 0.1
    #       615, 1
    #       735, 10
    #   Fig 5: mV and mA
    #       735, 10
    #       800, 30
    #       840, 50
    #       870, 70
    #       915, 100
    #       1040, 200
    #       1140, 300
    #       1220, 400
    #       1280, 500
    #       1340, 600
    #       1400, 700
    #       1435, 800
    pass

if 1:   # Data
    # Voltage is in mV, current is in mA
    d4148_V = [401, 433, 476, 508, 541, 582, 614, 646, 691, 729,
               771, 835, 861, 902, 978]
    d4148_i = [0.010, 0.0198, 0.0502, 0.1, 0.206, 0.508, 1.01, 2, 5.02, 10, 20.1,
               50, 70, 100, 201]
    d4148 = oDiode(d4148_V, d4148_i, "1N4148")
    d4004_V = [557, 590, 620, 660, 692, 721, 756, 775, 800, 818, 828]
    d4004_i = [0.5, 1.06, 2.02, 5.01, 10.1, 20.9, 50.9, 101, 203, 500, 1000]
    d4004 = oDiode(d4004_V, d4004_i, "1N4004")
if 1:   # Functions
    def PrintTable(voltage=False):
        diode.Table(voltage)
        exit(0)

if __name__ == "__main__":  
    d = {}  # Options dictionary
    diode = d4148
    args = ParseCommandLine(d)
    # Get diode = which diode model to use
    if d["-4"]:
        print("Diode = 1N4004")
        diode = d4004
    else:
        print("Diode = 1N4148")
    if d["-t"]:
        PrintTable(d["-v"])
    if args:
        for arg in args:
            if d["-v"]:     # Arguments are voltage in mV
                try:
                    print(f"{arg} mV  {diode.i(arg)} mA")
                except ValueError:
                    print(f"{arg} mV is out of bounds")
            else:           # Arguments are current in mA
                try:
                    print(f"{arg} mA  {diode.V(arg)} mV")
                except ValueError:
                    print(f"{arg} mA is out of bounds")
