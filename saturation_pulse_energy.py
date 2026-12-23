import numpy as np
from scipy.interpolate import interp1d, RegularGridInterpolator


# power = (percent power on the controller, power at 100khz rep rate, power at 200 khz reprate, power at 500 khz rep rate)
power1 = [(0, 0.0394, 0.0803, 0.203),
         (0.2, 0.102, 0.207, 0.520),
         (0.3, 0.161, 0.324, 0.806),
         (0.4, 0.237, 0.476, 1.179),
         (0.5, 0.331, 0.662, 1.64),
         (1, 1.062, 2.117, 5.22),
         (2, 1.863, 3.71, 9.13),
         (3, 2.9, 5.76, 14.12),
         (5, 4.76, 9.46, 23.22),
         (10, 9.27, 18.41, 45.0),
         (25, 23.58, 45.9, 114.6),
         (100, 94.32, 183.6, 458.4)]

power = power1

def get_laser_power(percent, reprate=100, method='linear'):
    """
    Get laser power for given percentage and repetition rate.

    Parameters:
    -----------
    percent : float
        Percentage power on the controller (0-25)
    reprate : float
        Repetition rate in kHz (100-500)
    method : str
        Interpolation method: 'linear' or 'cubic'

    Returns:
    --------
    float
        Laser power
    """
    # Convert data to numpy arrays
    data = np.array(power)
    percentages = data[:, 0]
    rep_rates = np.array([100, 200, 500])  # kHz

    # Create 2D interpolation
    if method == 'linear':
        # Linear interpolation in 2D
        power_values = data[:, 1:]

        # Interpolate along percentage axis for each repetition rate
        interp_funcs = []
        for i in range(len(rep_rates)):
            f = interp1d(percentages, power_values[:, i],
                         kind='linear', bounds_error=False, fill_value='extrapolate')
            interp_funcs.append(f)

        # Interpolate along repetition rate axis
        def interpolate_2d(p, rr):
            # First interpolate for given percentage at each known repetition rate
            powers_at_p = np.array([f(p) for f in interp_funcs])
            # Then interpolate across repetition rates
            f_rr = interp1d(rep_rates, powers_at_p, kind='linear',
                            bounds_error=False, fill_value='extrapolate')
            return f_rr(rr)

        return interpolate_2d(percent, reprate)

    else:  # cubic or other methods
        # Using RegularGridInterpolator for more sophisticated 2D interpolation
        power_grid = data[:, 1:].T  # Shape: (reprates, percentages)

        interpolator = RegularGridInterpolator(
            (rep_rates, percentages),
            power_grid,
            method=method,  # can change to 'cubic' if you have scipy >= 1.9
            bounds_error=False,
            fill_value=None
        )

        return interpolator((reprate, percent))[0]


def get_laser_power_simple(percent, reprate=100):
    """
    Simplified version using bilinear interpolation.
    """
    data = np.array(power)
    percentages = data[:, 0]
    rep_rates = np.array([100, 200, 500])
    power_values = data[:, 1:]

    # Find the rep rate
    idx_r = np.where(rep_rates == reprate)[0]
    if len(idx_r) == 0:
        raise ValueError(f"Unsupported repetition rate: {reprate}")
    idx_r = idx_r.item()

        # Linear interpolation across controller percentage
    result = np.interp(
        percent,
        percentages,
        power_values[:, idx_r]
    )

    return result / reprate


def get_laser_power_setting(power_setting, reprate):
    for ii in range(len(power_setting)):
        percent_min = get_laser_power(power_setting[ii][0], reprate=reprate[ii])
        percent_max = get_laser_power(power_setting[ii][1], reprate=reprate[ii])
        power_setting[ii] = tuple(np.array([percent_min, percent_max]))
    return power_setting


def pulse_energy_calculation():
    #https://pmc.ncbi.nlm.nih.gov/articles/PMC9210714/?utm_source=chatgpt.com#R20 gives the equation
    # https://pmc.ncbi.nlm.nih.gov/articles/PMC4206313/?utm_source=chatgpt.com
    #
    # For Gaussian temporal profile pulse 𝑔(2)𝑝=0.664, 𝑔(3)𝑝=0.51, and 𝑔(4)𝑝=0.415, and for hyperbolic-secant-squared pulse 𝑔(2)𝑝=0.587, 𝑔(3)𝑝=0.413, and 𝑔(4)𝑝=0.312.

    # Constants
    h = 6.62607015e-34  # J s
    c = 2.99792458e8  # m/s

    # Parameters
    wavelength = 1700e-9  # m
    tau = 95e-15  # s
    NA = 0.46
    gp3 = 0.51

    # 3-photon cross section
    sigma3_cm6s2 = 1e4 * 1e-82 #Qdot-605
    # sigma3_cm6s2 = 50 * 1e-84 #FITC-dextran
    # sigma3_cm6s2 = 10 * 1e-82  # Texas-Red
    sigma3 = sigma3_cm6s2 * (1e-2) ** 6  # m^6 s^2

    # Saturation pulse energy
    Esat = (
            (h * c * wavelength) /
            (np.pi * NA ** 2)
            * (tau ** 2 / (gp3 * sigma3)) ** (1 / 3)
    )

    print(f"Esat = {Esat:.3e} J")
    print(f"Esat = {Esat * 1e9:.3f} nJ")


# Example usage
if __name__ == "__main__":
    # Test cases
    pulse_energy_calculation()