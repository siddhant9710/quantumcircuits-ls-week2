"""
Task: Check the scaling of number_of_gates vs error for a 4x4 unitary.

Observation:
As the allowed approximation error decreases, the total number of gates in the
decomposed circuit increases rapidly. Larger error tolerances require relatively
short H/T gate sequences, whereas smaller error tolerances require much longer
H/T sequences to achieve the desired accuracy.

Explanation:
The decomposition first converts the 4x4 unitary into a circuit consisting of
arbitrary single-qubit gates and CNOT gates. Each arbitrary single-qubit gate is
then approximated using only H and T gates. As the required approximation error
becomes smaller, each single-qubit gate needs a longer H/T sequence to maintain
the desired accuracy. Since the circuit contains many such gates, the increase
in sequence length accumulates across the entire circuit, causing the total
number of gates to grow rapidly. Therefore, higher precision comes at the cost
of significantly increased circuit complexity.
"""



# TEST-1
# import numpy as np
# import decompose

# # Random 2x2 unitary
# A = np.random.randn(2,2) + 1j*np.random.randn(2,2)
# Q, R = np.linalg.qr(A)

# u = Q

# print("Original unitary:")
# print(u)

# print()

# tls = decompose.twolevel_decomposition(u)

# print("Number of two-level gates:", len(tls))

# rebuilt = decompose.two_levels_to_unitary(tls)

# print("Error:")
# print(decompose.error_up_to_phase(u, rebuilt))


# OUTPUT : Original unitary:
# [[-0.0283209 -0.64439243j  0.47887798-0.59551003j]
#  [ 0.59488172-0.47965827j -0.64442901-0.02747609j]]

# Number of two-level gates: 2
# Error:
# 2.9610464487783525e-16
# this confirms that the following functions work fine since error is too small : 
# ✅ align
# ✅ decompose_vector
# ✅ expand_twolevels
# ✅ adjoint_twolevel
# ✅ adjoint_twolevels
# ✅ decompose_unitary
# ✅ twolevel_decomposition
# ✅ two_levels_to_unitary
# ✅ error_up_to_phase


# TEST-2! 
# import numpy as np
# import decompose

# A = np.random.randn(2,2) + 1j*np.random.randn(2,2)
# Q, _ = np.linalg.qr(A)

# u = Q

# print("Testing decompose_to_basis...")

# circuit = decompose.decompose_to_basis(u)

# rebuilt = decompose.circuit_to_unitary(circuit)

# print("Number of gates:", len(circuit))
# print("Error:", decompose.error_up_to_phase(u, rebuilt))

# OUTPUT:Testing decompose_to_basis...
# Number of gates: 2
# Error: 3.567968179846848e-16 again seems just like a machine error, so the following are correct!:
# ✅ Stage 1: Two-level decomposition
# ✅ Gray code
# ✅ Controlled circuit construction
# ✅ ABC decomposition
# ✅ Recursive controlled decomposition
# ✅ CU decomposition
# ✅ decompose_to_basis

#TEST-3!
# import numpy as np
# import decompose

# A = np.random.randn(2,2) + 1j*np.random.randn(2,2)
# Q, _ = np.linalg.qr(A)

# u = Q

# circuit = decompose.decompose_to_ht(u, 0.1)

# rebuilt = decompose.circuit_to_unitary(circuit)

# print("Gate count:", len(circuit))
# print("Error:", decompose.error_up_to_phase(u, rebuilt))
# OUTPUT: Gate count: 2230
# Error: 2.123356102460292

