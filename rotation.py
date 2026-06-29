import numpy as np
from dataclasses import dataclass

# Use a single complex dtype for numpy everywhere.
DTYPE = np.complex128

INV_SQRT2 = 1.0 / np.sqrt(2.0)
H = INV_SQRT2 * np.array([[1, 1], [1, -1]], dtype=DTYPE)

# LAMBDA_PI is the base rotation angle realized by the H/T building blocks:
# cos(LAMBDA_PI) = cos^2(pi/8) = (1 + 1/sqrt2)/2. Because LAMBDA_PI / (2 pi) is
# irrational, the multiples {k * LAMBDA_PI mod 2 pi} densely fill [0, 2 pi).
LAMBDA_PI = np.arccos((1.0 + INV_SQRT2) / 2.0)
TWO_PI = 2.0 * np.pi

@dataclass
class Bloch:
    """Axis-angle (Bloch) form of a 2x2 unitary G:

        G = e^{i alpha} (cos(theta/2) I - i sin(theta/2) (n . sigma))

    i.e. a global phase e^{i alpha} times a rotation by angle `theta` about the
    Bloch-sphere axis `n`. Here (n . sigma) = n_x X + n_y Y + n_z Z.
    """

    alpha: float  # global phase
    n: np.ndarray  # unit rotation axis, shape (3,): [n_x, n_y, n_z]
    theta: float  # rotation angle



def to_bloch(g: np.ndarray) -> Bloch:
    """Recover the Bloch form (alpha, n, theta) of a 2x2 unitary `g`."""
    alpha = 0.5 * np.angle(np.linalg.det(g))
    su2 = g * np.exp(-1j * alpha) #now det of this matrix is 1
    cos_half = np.real(np.trace(su2)) / 2
    cos_half = np.clip(cos_half, -1.0, 1.0) #if by mistake floating point error makes cos go out of range
    theta = 2 * np.arccos(cos_half)
    s = np.sin(theta / 2)
        if np.isclose(s, 0):
        axis = np.array([1.0, 0.0, 0.0]) #arbitrary
    else:
    nx = -np.imag(su2[0,1]) / s 
    ny = -np.real(su2[0,1]) / s
    nz = -np.imag(su2[0,0]) / s
    axis = np.array([nx, ny, nz])
    axis = axis / np.linalg.norm(axis) #if by mistake floating point error makes |n| close to 1 but not 1
    return Bloch(alpha, axis, theta)

# n1, n2 are two orthogonal Bloch-sphere axes (n1 . n2 == 0)
# TODO: fill in the two orthogonal rotation axes (each a length-3
# unit vector [x, y, z])
cot = 1 / np.tan(np.pi / 8)
n1 = np.array([
    -cot,
    1.0,
    cot
])
n1 /= np.linalg.norm(n1)

n2 = np.array([
    1 / np.sqrt(2),
    np.sqrt(2) * cot,
    -1 / np.sqrt(2)
])
n2 /= np.linalg.norm(n2)

# frame derived from the axes (given)
# take the dot product of the Bloch axis with these
# the minus sign arises from the double cover issue
a1 = -n1
a2 = -n2
a3 = np.cross(a1, a2)


def n1n2n1_angles(b: Bloch) -> tuple[float, float, float, float]:
    """Factor the rotation part of a unitary (given as its Bloch form `b`) as
        u = e^{i global_phase} * Rn1(alpha) * Rn2(beta) * Rn1(gamma)

    where Ra(angle) is a rotation by `angle` about axis a, and {a1, a2, a3} is
    the orthonormal frame defined above. Returns (alpha, beta, gamma, global_phase).
    """
    # TODO(student): implement using the steps above.
    x = np.dot(b.n, a1)
    y = np.dot(b.n, a2)
    z = np.dot(b.n, a3)
    sin_phi = np.sin(b.theta)
    cos_phi = np.cos(b.theta)

    cos_beta = np.sqrt(cos_phi**2 + (x * sin_phi)**2)
    cos_beta = np.clip(cos_beta, -1.0, 1.0)

    beta = np.arccos(cos_beta)
    sin_beta = np.sin(beta)

    sum_angle = np.arctan2(
        -(x * sin_phi),
        cos_phi
    )

    diff_angle = np.arctan2(
        z * sin_phi,
        -(y * sin_phi)
    )

    alpha = 0.5 * (sum_angle - diff_angle)
    gamma = 0.5 * (sum_angle + diff_angle)

    return alpha, beta, gamma, b.alpha


def approx_angle_with_tolerance(angle: float, tolerance: float) -> int:
    """Find an integer multiple k such that
        (k * LAMBDA_PI) mod 2*pi  ~=  angle   (within `tolerance`)
    Since LAMBDA_PI / (2 pi) is irrational, such a k always exists; search
    k = 1, 2, 3, ... and return the first one whose wrapped multiple lands within
    `tolerance` of `angle` (compare both as angles in [0, 2 pi)).

    Hint:
      * wrap an angle into [0, 2 pi)
      * the angular distance between two wrapped angles a, b is
        min(|a - b|, TWO_PI - |a - b|) (so 0.01 and 2*pi - 0.01 count as close).
    """
    # TODO(student): implement using the hint above.
        angle = angle % TWO_PI

    k = 1
    while True:

        candidate = (k * LAMBDA_PI) % TWO_PI

        distance = abs(candidate - angle)
        distance = min(distance, TWO_PI - distance)

        if distance <= tolerance:
            return k

        k += 1


def decompose_2x2(u: np.ndarray, tolerance: float) -> tuple[int, int, int]:
    """Approximate a 2x2 unitary `u` as a product of powers of M1 and M2:

        u  ~=  M1^k * M2^l * M1^m     (up to a global phase)

    where M1 is a rotation about axis a1 and M2 a rotation about axis a2, each by
    the base angle realized by the H/T building blocks. Returns the powers
    (k, l, m).

    Steps (combine the two functions above):

      1. Get the Bloch form of u (to_bloch), then factor its rotation into the
         three frame angles with n1n2n1_angles:
             alpha, beta, gamma, _global_phase = n1n2n1_angles(to_bloch(u))
         alpha and gamma are rotations about a1 (realized by powers of M1);
         beta is a rotation about a2 (realized by powers of M2).

      2. Convert each angle to an integer power with approx_angle_with_tolerance:
             k = approx_angle_with_tolerance(alpha, tolerance)   # power of M1
             l = approx_angle_with_tolerance(beta,  tolerance)   # power of M2
             m = approx_angle_with_tolerance(gamma, tolerance)   # power of M1
         (Mind the relationship between a target rotation angle and the base
         angle each application of M1/M2 adds.)

      3. Return (k, l, m).
    """
    # TODO(student): implement using the steps above.
        bloch = to_bloch(u)

    alpha, beta, gamma, _ = n1n2n1_angles(bloch)

    k = approx_angle_with_tolerance(alpha, tolerance)
    l = approx_angle_with_tolerance(beta, tolerance)
    m = approx_angle_with_tolerance(gamma, tolerance)

    return k, l, m
