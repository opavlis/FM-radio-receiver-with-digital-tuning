"""Management of saved radio stations."""

import config


def _same(a, b): 
    """Check if two frequencies are almost the same."""
    return abs(a - b) < 0.05


class Presets:
    def __init__(self, freqs=None): 
        # Remove duplicates, sort frequencies and limit the list size
        self.freqs = sorted(set(freqs or []))[:config.MAX_PRESETS]

    def __len__(self): 
        """Return the number of saved stations."""
        return len(self.freqs)

    def index_of(self, freq): 
        """Find the index of a saved frequency."""
        for i, f in enumerate(self.freqs):
            if _same(f, freq):
                return i
        return None

    def add(self, freq):                                                                 
        """Add a new station to the preset list."""

        # Check if the station is already saved
        if self.index_of(freq) is not None:
            return "exists"

        # Check if the preset list is full
        if len(self.freqs) >= config.MAX_PRESETS:                                        
            return "full"

        # Add the frequency and sort the list
        self.freqs.append(freq)
        self.freqs.sort()
        return "saved"

    def remove(self, freq):
        """Remove a station from the preset list."""
        i = self.index_of(freq)
        if i is None:
            return False
        del self.freqs[i]
        return True

    def next_from(self, freq):                                                                                                                                 
        """Return the nearest higher saved frequency."""
        if not self.freqs:
            return None
        for f in self.freqs:
            if f > freq + 0.05:
                return f
        return self.freqs[0]

    def prev_from(self, freq):                                                        
        """Return the nearest lower saved frequency."""
        if not self.freqs:
            return None
        for f in reversed(self.freqs):
            if f < freq - 0.05:
                return f
        return self.freqs[-1]

    def label(self, freq):                                                          
        """Create a preset label for the display."""

        # Get station index and total number of saved stations
        i = self.index_of(freq)
        n = len(self.freqs)

        # Show P-/8 if the current station is not saved
        if i is None:
            return "P-/%d" % n
        # Show preset position and total count, for example P3/8    
        return "P%d/%d" % (i + 1, n)
