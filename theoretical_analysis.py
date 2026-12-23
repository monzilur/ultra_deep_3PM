import numpy as np
import matplotlib.pyplot as plt
from scipy.constants import h, c


# ============================================================
# EXPERIMENTAL PARAMETERS
# ============================================================

NA = 0.8
PULSE_DURATION_FS = 60.0

# Gaussian temporal factors
G2 = 0.664
G3 = 0.510

# Repetition rate (Hz)
REPETITION_RATE = 100_000.0

# Pulse energy used for Figure S6(A)
DEFAULT_PULSE_ENERGY_NJ = 1.0

# At 1260 nm, Figure S6(A) uses a different pulse energy
SPECIAL_PULSE_ENERGY_NJ = 0.6
SPECIAL_WAVELENGTH_NM = 1260


# ============================================================
# DEPTH EXPERIMENT PARAMETERS
# ============================================================

WAVELENGTH_NM = 1332.0
FOCUS_PULSE_ENERGY_NJ = 2.0
EAL_UM = 300.0


# ============================================================
# SPATIAL GEOMETRY FACTORS
# ============================================================

# These should be replaced by the appropriate values from
# the microscope derivation if they are not equal to 1.
A2 = 1.0
A3 = 1.0


# ============================================================
# TEXAS RED CROSS-SECTIONS
#
# sigma2:
#     10^-50 cm^4 (s/photon)
#
# sigma3:
#     10^-82 cm^6 (s/photon)^2
# ============================================================

SIGMA2 = {
    1220: 4.0,
    1240: 1.8,
    1260: 0.28,
    1280: 0.033,
    1300: 0.018,
    1320: 0.0085,
    1340: 0.0037,
    1360: 0.0012,
}

SIGMA3 = {
    1260: 70.0,
    1280: 9.0,
    1300: 11.0,
    1320: 11.0,
    1340: 11.0,
    1360: 8.0,
    1650: 1.0,
    1700: 0.55,
}


# ============================================================
# BASIC CONVERSION FUNCTIONS
# ============================================================

def get_pulse_energy(wavelength_nm):
    """Return the pulse energy used for a given wavelength."""

    if wavelength_nm == SPECIAL_WAVELENGTH_NM:
        return SPECIAL_PULSE_ENERGY_NJ

    return DEFAULT_PULSE_ENERGY_NJ


def calculate_photons_per_pulse(pulse_energy_nJ, wavelength_nm):
    """
    Calculate the number of photons in one laser pulse.

        N = E / (hc / lambda)
          = E * lambda / (hc)

    Energy is supplied in nJ and wavelength in nm.
    """

    energy_J = pulse_energy_nJ * 1e-9
    wavelength_m = wavelength_nm * 1e-9

    return energy_J * wavelength_m / (h * c)


def calculate_photon_flux(
    pulse_energy_nJ,
    wavelength_nm,
    repetition_rate
):
    """
    Calculate the time-averaged photon flux.

        <P(t)> = N_photons * f
    """

    photons = calculate_photons_per_pulse(
        pulse_energy_nJ,
        wavelength_nm
    )

    return photons * repetition_rate


# ============================================================
# CROSS-SECTION FUNCTIONS
# ============================================================

def interpolate_cross_section(data, wavelength_nm):
    """
    Linearly interpolate a cross-section at a specified
    wavelength.

    The wavelength must lie within the supplied data range.
    """

    wavelengths = np.array(
        sorted(data.keys()),
        dtype=float
    )

    values = np.array(
        [data[wavelength] for wavelength in wavelengths],
        dtype=float
    )

    if not wavelengths.min() <= wavelength_nm <= wavelengths.max():
        raise ValueError(
            f"Wavelength {wavelength_nm} nm is outside "
            f"the available range "
            f"{wavelengths.min():.0f}-{wavelengths.max():.0f} nm."
        )

    return np.interp(
        wavelength_nm,
        wavelengths,
        values
    )


def get_cross_sections(wavelength_nm):
    """
    Return the 2P and 3P cross-sections at a wavelength.

    The returned values are converted from the tabulated
    units to absolute cm-based units.
    """

    sigma2 = interpolate_cross_section(
        SIGMA2,
        wavelength_nm
    ) * 1e-50

    sigma3 = interpolate_cross_section(
        SIGMA3,
        wavelength_nm
    ) * 1e-82

    return sigma2, sigma3


# ============================================================
# S3P / S2P
# ============================================================

def calculate_s3p_over_s2p(
    wavelength_nm,
    pulse_energy_nJ,
    sigma2,
    sigma3,
    na=NA,
    g2=G2,
    g3=G3,
    pulse_duration_fs=PULSE_DURATION_FS
):
    """
    Calculate the ratio S3P/S2P.

    Using Eq. (8):

        S3P/S2P =
            [3.5*pi*NA^2/12]
            * [g3/g2]
            * [sigma3/sigma2]
            * N
            / [tau * lambda^2]

    where:

        N     = photons per pulse
        tau   = pulse duration
        lambda is expressed in cm.

    The repetition rate cancels because the pulse energy,
    rather than average power, is used.
    """

    photons = calculate_photons_per_pulse(
        pulse_energy_nJ,
        wavelength_nm
    )

    tau = pulse_duration_fs * 1e-15
    wavelength_cm = wavelength_nm * 1e-7

    return (
        (3.5 * np.pi * na**2 / 12)
        * (g3 / g2)
        * (sigma3 / sigma2)
        * photons
        / (tau * wavelength_cm**2)
    )


# ============================================================
# SIGNAL CALCULATIONS
# ============================================================

def calculate_S2P(
    g2,
    f,
    tau,
    sigma2,
    photon_flux,
    wavelength_cm,
    a2=A2
):
    """
    Calculate the 2P fluorescence signal rate.

        S2P =
            (1/2)
            * [g2 / (f*tau)]
            * sigma2
            * [a2 * P^2]
            / [8*pi*lambda]

    P is the time-averaged photon flux.
    """

    return (
        0.5
        * (g2 / (f * tau))
        * sigma2
        * (a2 * photon_flux**2)
        / (8 * np.pi * wavelength_cm)
    )


def calculate_S3P(
    g3,
    f,
    tau,
    sigma3,
    photon_flux,
    wavelength_cm,
    na=NA,
    a3=A3
):
    """
    Calculate the 3P fluorescence signal rate.

        S3P =
            (1/3)
            * [g3 / (f*tau)^2]
            * sigma3
            * [a3 * NA^2 * P^3]
            / [8*lambda^3]

    P is the time-averaged photon flux.
    """

    return (
        (1 / 3)
        * (g3 / (f * tau)**2)
        * sigma3
        * (a3 * na**2 * photon_flux**3)
        / (8 * wavelength_cm**3)
    )


# ============================================================
# DEPTH CALCULATION
# ============================================================

def calculate_surface_pulse_energy(
    depth_um,
    focus_pulse_energy_nJ,
    eal_um
):
    """
    Calculate the pulse energy at the tissue surface required
    to produce a specified pulse energy at depth.

        E_focus = E_surface * exp(-z/EAL)

    Therefore:

        E_surface = E_focus * exp(z/EAL)
    """

    return focus_pulse_energy_nJ * np.exp(
        depth_um / eal_um
    )

if __name__ == "__main__":

    calculate_photon_flux()