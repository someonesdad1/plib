'''

Todo
    - Generate reverse bias data for 1N4148
    - Implement the file interface to Diode
    - Fill out the Manpage() data.

    - The data files can contain notes that can explain the sample size and deviations.

Practical i(V) models of diodes
        
'''
if 1:  # Header
    if 1:   # Standard imports
        import collections
        import getopt
        import math
        import os
        import pathlib
        import re
        import sys
    if 1:   # Custom imports
        try:
            import scipy
            interp1d = scipy.interpolate.interp1d
        except ImportError:
            # We need scipy's linear interpolation routine.  Here's a pure-python
            # replacement for it written by Gemini.
            from interp1d import Interp1d
            interp1d = Interp1d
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
        t = trm.TrmDP()
        g = dptypes.Constant()
        g.dbg = False
    if 1:   # Setting state
        x = flt(0)
        x.u = True      # Make sure flt instances print microamperes as μA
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
            -e      Print extended table
            -H      Print manpage
            -n n    Number of significant digits [{d["-n"]}]
            -t      Print a table of voltage & current values
            -v      Interpret the arguments as voltages; print the currents
        '''))
        exit(status)
    def ParseCommandLine(d):
        d["-4"] = False  # Use 1N4004 diode
        d["-e"] = False  # Print extended tables
        d["-n"] = 3      # Number of significant digits
        d["-t"] = False  # Print a table
        d["-v"] = False  # Interpret arguments as voltages
        try:
            opts, args = getopt.getopt(sys.argv[1:], "4eHhn:tv")
        except getopt.GetoptError as e:
            print(str(e))
            exit(1)
        for o, a in opts:
            if o[1] in list("4etv"):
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
if 0:   # Original Diode class
    class oDiode:
        def __init__(self, V_mV, i_mA, name):
            self.V_mV = V_mV
            self.i_mA = i_mA
            self.name = name
            self.V_vs_i = scipy.interpolate.interp1d(self.i_mA, self.V_mV)
            self.i_vs_V = scipy.interpolate.interp1d(self.V_mV, self.i_mA)
        def V(self, i_mA):
            if i_mA <= 0.001 and "1N4148" in self.name:
                return flt(self.V_low_mV(i_mA))
            return flt(self.V_vs_i(i_mA))
        def i(self, V_mV):
            if V_mV <= 281 and "1N4148" in self.name:
                return flt(self.i_low_mA(V_mV))
            return flt(self.i_vs_V(V_mV))
        def V_low_mV(self, i_mA):
            '''1N4148 forward voltage below or at 1 μA.
            Input: diode current in mA.
            Output: diode voltage in mV.
            '''
            if i_mA < 0:
                raise ValueError("Can't have negative current")
            elif i_mA == 0:
                return flt(0)
            return flt(281 + 115*math.log10((i_mA/1e3)/(1e-6)))
        def i_low_mA(self, V_mV):
            '''1N4148 forward current below or at 281 mV.
            Input: diode voltage in mV.
            Output: diode current in mA.
            '''
            return flt(0.001*10**((V_mV - 281)/115))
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
                o = [["i", "V", "R"]]
                start, stop = int(self.i_mA[0]), int(self.i_mA[-1])
                # Microamp data (convert to mA)
                μA = [flt(i/1000) for i in (
                    0.01, 0.05, 0.1, 0.5, 0.750, 
                    1, 2, 3, 4, 5, 6, 7, 8, 9, 
                    10, 20, 30, 40, 50, 60, 70, 80, 90,
                    100, 200, 300, 400, 500, 600, 700, 800, 900,
                    1000, 2000, 3000, 4000, 5000, 6000, 7000, 8000, 9000)]
                for i_mA in μA:
                    try:
                        V_mV = self.V(i_mA)
                        if 0:
                            print(f"  {i_mA}    {V_mV}")
                        if i_mA < 1:
                            o.append([f"{i_mA*1000} μA", f"{V_mV} mV", f"{V_mV/i_mA} Ω"])
                        else:
                            o.append([f"{i_mA} mA", f"{V_mV} mV", f"{V_mV/i_mA} Ω"])
                    except ValueError:  # Interpolation failed
                        continue
                for i_mA in range(start, stop, 10):
                    if i_mA > 100 and int(i_mA) % 50 != 0:
                        continue
                    try:
                        V_mV = self.V(i_mA)
                        if 0:
                            print(f"  {i_mA:3d}    {V_mV}")
                        o.append([f"{i_mA:3d} mA", f"{V_mV} mV", f"{V_mV/i_mA} Ω"])
                    except Exception:
                        continue
            tt.print(o, style=" "*15, alignment="c"*3)
        def Table_i(self):
            '''Print the table indexed by current.  This is the form I'll use the most,
            so it gives the most detail.
            '''
            o = [["i", "V", "R"]]
            I = list(range(1, 10)) + list(range(10, 100, 10)) + list(range(100, 1000, 100))
            for i_nA in I:
                if i_nA < 10:
                    continue
                i_mA = i_nA/1e6    
                V_mV = flt(self.V(i_mA))
                # Put in pure SI form
                i_A = flt(i_mA/1000)
                V_V = flt(V_mV/1000)
                R = flt(V_V/i_A)
                o.append([f"{i_A.engsi}A", f"{V_V.engsi}V", f"{R.engsi}Ω"])
            for i_uA in I:
                i_mA = i_uA/1e3
                V_mV = flt(self.V(i_mA))
                # Put in pure SI form
                i_A = flt(i_mA/1000)
                V_V = flt(V_mV/1000)
                R = flt(V_V/i_A)
                o.append([f"{i_A.engsi}A", f"{V_V.engsi}V", f"{R.engsi}Ω"])
            for i_mA in I:
                if i_mA >= 200:
                    continue
                V_mV = flt(self.V(i_mA))
                # Put in pure SI form
                i_A = flt(i_mA/1000)
                V_V = flt(V_mV/1000)
                R = flt(V_V/i_A)
                o.append([f"{i_A.engsi}A", f"{V_V.engsi}V", f"{R.engsi}Ω"])
            tt.print(o, style=" "*15, alignment="c"*3)
if 1:   # New diode class that handles forward and reverse i(V)
    class Diode:
        '''Use this class to represent diodes that have measured forward and reverse
        characteristics.
        '''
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

            The data file format is (.x denotes a keyword and will start a new section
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
            self.name = name
            if forward_i_vs_V is None:
                self.GetData(file)
            else:
                # Our data are in the tuples
                self.i_fwd, self.V_fwd = forward_i_vs_V   # Forward data
                if 1:   # Convert to array of flt
                    self.i_fwd = [flt(j) for j in self.i_fwd]
                    self.V_fwd = [flt(j) for j in self.V_fwd]
                self.V_vs_i_fwd = scipy.interpolate.interp1d(self.i_fwd, self.V_fwd)
                self.i_vs_V_fwd = scipy.interpolate.interp1d(self.V_fwd, self.i_fwd)
                if reverse_i_vs_V is not None:
                    self.i_rev, self.V_rev = reverse_i_vs_V   # Reverse data
                    if 1:   # Convert to array of flt
                        self.i_rev = [flt(j) for j in self.i_rev]
                        self.V_rev = [flt(j) for j in self.V_rev]
                    try:
                        self.V_vs_i_rev = scipy.interpolate.interp1d(self.i_rev, self.V_rev)
                        self.i_vs_V_rev = scipy.interpolate.interp1d(self.V_rev, self.i_rev)
                    except Exception:
                        # Reverse data may not exist
                        self.V_vs_i_rev = None
                        self.i_vs_V_rev = None
        def V(self, i_A, reverse=False):
            '''Return the voltage in V for the given current in A.  If reverse is True,
            then the current is the reverse current.
            '''
            if reverse:
                if self.V_vs_i_rev is None:
                    return None
                return flt(self.V_vs_i_rev(i_A))
            else:
                return flt(self.V_vs_i_fwd(i_A))
        def i(self, V_V, reverse=False):
            '''Return the current in A for the given voltage in V.  If reverse is True,
            then the current returned is the the reverse current for the applied
            voltage.
            '''
            if reverse:
                if self.V_vs_i_rev is None:
                    return None
                return flt(self.i_vs_V_rev(V_V))
            else:
                return flt(self.i_vs_V_fwd(i_A))
        def Table(self, voltage=False):
            'Print a table; if voltage is true, print i(V) else V(i)'
            # ∞∞ Need to include arguments to print the desired values; if None, then
            # print the object's default range.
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
        def GetData(file):
            raise Exception("Not implemented")
    class D1N4148(Diode):
        'Diode model based on the Fairchild Jan 2007 datasheet'
        def __init__(self):
            self.name = "1N4148"
            self.notes = dedent('''
                Maximum ratings 
                  Maximum repetitive reverse voltage = 100 V
                  Average rectified forward current = 200 mA
                  DC forward current = 300 mA
                  Recurrent peak forward current = 400 mA
                  Non-repetitive peak forward current 
                      1s pulse = 1 A
                      1 μs pulse = 4 A
                  Operating junction temperature = 175 °C
                Characteristics at 25 °C
                  Forward voltage @ 5 mA:  0.62 to 0.72
                  Forward voltage @ 10 mA: 1.0 V max
                  Reverse leakage:  25 nA @ 20 V; 50 μA @ 20 V and 150 °C
            ''')
            # For currents <= 10 mA, we use the semilog relationship shown in the
            # datasheet.  For higher currents, we use interpolation from figure 5
            # in the Fairchild datasheet.
            if 1:   # Datasheet interpolation
                V_mV = (735, 800, 840, 870, 915, 1040, 1140, 1220, 1280, 1340, 1400, 1435)
                i_mA = ( 10,  30,  50,  70, 100,  200,  300,  400,  500,  600,  700,  800)
                V = [flt(i/1000) for i in V_mV]
                i = [flt(j/1000) for j in i_mA]
                self.i_vs_V_fwd = scipy.interpolate.interp1d(V, i)
                self.V_vs_i_fwd = scipy.interpolate.interp1d(i, V)
            if 1:   # Math model
                # Use a math model for <= 10 mA:  From fig 3 & 4 in Fairchild datasheet, 
                # points for linear regression are:
                #   (x, y) for HP-42s linear regression:
                #   (0.5, -4)
                #   (0.735, -2)
                # Model parameters:  m = slope, b = y intercept
                # This is for a semilog plot.
                self.m, self.b = 8.5106, -8.2553
        def V(self, i_A, reverse=False):
            '''Return the voltage in V for the given current in A.  If reverse is True,
            then the current is the reverse current.
            '''
            if not i_A:
                return flt(0)
            elif i_A < 0:
                raise ValueError("Current cannot be negative")
            if reverse:
                raise Exception("Not implemented")
            else:
                if i_A <= 10e-3:    # Use math model for <= 10 mA
                    V_V = flt((math.log10(i_A) - self.b)/self.m)
                    return V_V
                else:
                    # Use interpolation
                    return self.V_vs_i_fwd(i_A)
        def i(self, V_V, reverse=False):
            '''Return the current in A for the given voltage in V.  If reverse is True,
            then the current returned is the the reverse current for the applied
            voltage.
            '''
            if not V_V:
                return flt(0)
            elif V_V < 0:
                raise ValueError("Voltage cannot be negative")
            if reverse:
                raise Exception("Not implemented")
            else:
                if V_V <= 0.735:    # This is for currents <= 10 mA
                    # From fig 3 & 4 in Fairchild datasheet
                    return flt(10**(self.m*V_V + self.b))
                else:
                    # Use interpolation
                    return self.i_vs_V_fwd(V_V)
        def Table(self, voltage=False):
            'Print a table; if voltage is true, print i(V) else V(i)'
            if voltage:
                self.Table_V()
            else:
                self.Table_i()
        def Table_V(self):
            'Print the table indexed by voltage'
            extended = d["-e"]
            x = flt(0)
            o = [["V", "i", "R"]]
            if extended:
                V = list(range(300, 1001, 10)) + [1100, 1200, 1300, 1400]
                V = [30, 50, 75, 100, 150, 200, 250] + V
            else:
                V = list(range(300, 1001, 20)) + [1100, 1200, 1300, 1400]
            with x:
                x.N = 2     # Use only two figures
                for mV in V:
                    V_V = flt(mV/1000)
                    try:
                        i_A = flt(self.i(V_V))
                    except ValueError:
                        continue
                    R = flt(V_V/i_A)
                    o.append([f"{V_V.engsi}V", f"{i_A.engsi}A", f"{R.engsi}Ω"])
                tt.print(o, style=" "*15, alignment="c"*3)
        def Table_i(self):
            'Print the table indexed by current'
            extended = d["-e"]
            o = [["i", "V", "R"]]
            I = list(range(1, 10)) + list(range(10, 100, 10)) + list(range(100, 1000, 100))
            if extended:
                for i_nA in I:
                    if i_nA < 10:
                        continue
                    i_A = flt(i_nA*1e-9)
                    V_V = flt(self.V(i_A))
                    R = flt(V_V/i_A)
                    o.append([f"{i_A.engsi}A", f"{V_V.engsi}V", f"{R.engsi}Ω"])
            for i_uA in I:
                i_A = flt(i_uA*1e-6)
                V_V = flt(self.V(i_A))
                R = flt(V_V/i_A)
                o.append([f"{i_A.engsi}A", f"{V_V.engsi}V", f"{R.engsi}Ω"])
            for i_mA in I:
                if (i_mA > 800) or (not extended and i_mA > 100):
                    continue
                i_A = flt(i_mA*1e-3)
                V_V = flt(self.V(i_A))
                R = flt(V_V/i_A)
                o.append([f"{i_A.engsi}A", f"{V_V.engsi}V", f"{R.engsi}Ω"])
            tt.print(o, style=" "*15, alignment="c"*3)
    if 0:   # Measured 1N4148 data
        # The following data were measured on 27 Dec 2026 around 11 am for a 1N4148 diode
        # from my Altoids "Diodes, LED" box.  The Aneng 870 measured the current and the
        # Aneng AOS03 measured the voltage across the diode.  For the first set of data I
        # used the HP E3615A#2 power supply; for the second, the HP 6115A because it was
        # easier to set to the currents of the first test (finicky adjustments).  Room
        # temperature was 22 °C.
        #
        # Column 0 is current in μA through diode, column 1 is voltage in mV across diode
        data1 = '''
            0.05      123.8
            0.13      180.23
            0.75      268.6
            1.07      284.6
            2.03      316.7
            5.86      368.6
            10.43     396.2
            21.88     431.3
            46        465.3
            78        489.7
            104.44    503.4
            201.6     533.6
            335       557
            482.3     573.6
            756.8     594.3
            909.9     602.7
            1045.9    608.9
            1517.8    626
            1929.8    637.1
            2147      642.2
            3967      671
            6017      691.5
            8726      710.4
            10911     722.3
            20240     757.4
            30450     782.9
            53400     821.5
            76050     849
            100220    872.7
            128820    896.5
            148820    911.5
            178200    932.2
            197150    944.4
        '''
        # The following is a repeat of the first measurements, showing (except for the first
        # three low current measurements) that the repeatability is around ±2 parts out of
        # 1000 (based on calculating the diode's resistance and comparing the resistance
        # ratio).
        data2 = '''
            0.05      118.4
            0.15      179.9
            0.75      266.2
            1.07      284.8
            2.03      317.4
            5.86      369.6
            10.44     397.3
            21.88     432.2
            46        466.6
            78        490.6
            104.5     504
            201.7     534
            334.9     557
            482.3     573.6
            756.1     593.9
            909.3     602.3
            1045      608.6
            1515      625.6
            1929.6    636.7
            2144      641.6
            3969      670.6
            6021      690.9
            8729      710
            10925     721.8
            20260     757.1
            30440     782.4
            53420     821.3
            76080     848.7
            100240    872.6
            128830    896.5
            148850    911.4
            178220    931.7
            197180    943.9
        '''
    # Model for the 1N4148 diode
    d1N4148 = D1N4148()
if 1:   # 1N4004 model
    d4004_V = [557, 590, 620, 660, 692, 721, 756, 775, 800, 818, 828]
    d4004_i = [0.5, 1.06, 2.02, 5.01, 10.1, 20.9, 50.9, 101, 203, 500, 1000]
    d1N4004 = Diode("1N4004", (d4004_V, d4004_i), None)
if 1:   # Functions
    def PrintTable(voltage=False):
        diode.Table(voltage)
        exit(0)

if __name__ == "__main__":  
    d = {}  # Options dictionary
    args = ParseCommandLine(d)
    # Get diode = which diode model to use
    if d["-4"]:
        print("Diode = 1N4004")
        diode = d4004
    else:
        print("Diode = 1N4148")
        diode = d1N4148
    if not args or d["-t"]:
        PrintTable(d["-v"])
    else:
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
