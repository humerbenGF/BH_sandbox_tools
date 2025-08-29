import numpy as np

def linear_interp_extrap(x, y, x1):
    """
    Perform linear interpolation and extrapolation.
    
    Parameters:
    - x: Array of x-values.
    - y: Array of y-values.
    - x1: The x-value where interpolation/extrapolation is needed.
    
    Returns:
    - y1: Interpolated or extrapolated y-value at x1.
    """
    if x1 < x[0]:
        # Linear extrapolation for x1 < min(x)
        slope = (y[1] - y[0]) / (x[1] - x[0])
        y1 = y[0] + slope * (x1 - x[0])
    elif x1 > x[-1]:
        # Linear extrapolation for x1 > max(x)
        slope = (y[-1] - y[-2]) / (x[-1] - x[-2])
        y1 = y[-1] + slope * (x1 - x[-1])
    else:
        # Linear interpolation within range
        y1 = np.interp(x1, x, y)
    
    return y1