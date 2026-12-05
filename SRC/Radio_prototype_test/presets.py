"""List of saved stations (presets)."""

import config


def _same(a, b):                                                                       
    return abs(a - b) < 0.05


class Presets:
    def __init__(self, freqs=None):                                                      
        self.freqs = sorted(set(freqs or []))[:config.MAX_PRESETS]

    def __len__(self):                                                                  
        return len(self.freqs)

    def index_of(self, freq):                                                            
        for i, f in enumerate(self.freqs):
            if _same(f, freq):
                return i
        return None

    def add(self, freq):                                                                 
        """Returns 'saved', 'exists', or 'full'."""
        if self.index_of(freq) is not None:
            return "exists"
        if len(self.freqs) >= config.MAX_PRESETS:                                        
            return "full"
        self.freqs.append(freq)
        self.freqs.sort()
        return "saved"

    def remove(self, freq):                                                              
        i = self.index_of(freq)
        if i is None:
            return False
        del self.freqs[i]
        return True

    def next_from(self, freq):                                                                                                                                 
        """Nearest higher station (wrapping around to the start), or None."""
        if not self.freqs:
            return None
        for f in self.freqs:
            if f > freq + 0.05:
                return f
        return self.freqs[0]

    def prev_from(self, freq):                                                        
        """Nearest lower station (wrapping around to the end), or None."""
        if not self.freqs:
            return None
        for f in reversed(self.freqs):
            if f < freq - 0.05:
                return f
        return self.freqs[-1]

    def label(self, freq):                                                          
        """Text like 'P3/8', or 'P-/8' when the frequency is not saved."""
        i = self.index_of(freq)
        n = len(self.freqs)
        if i is None:
            return "P-/%d" % n
        return "P%d/%d" % (i + 1, n)
        