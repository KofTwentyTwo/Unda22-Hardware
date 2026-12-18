* SPDX-License-Identifier: CERN-OHL-P-2.0
* Sensitivity only. L0 immediately after the shunt, return to PROT.
Lsh km pri0 {lsh}
L0 pri0 st 4.896u
R0 st cut 1.4m
Cp0 pri0 0 50p
Lfly cut fly 5n
Cfly fly prot 1n
Bfly fly prot I=max(0,(v(fly,prot)-0.37)/3m)
