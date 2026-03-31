import sys
import numpy as np
import matplotlib.pyplot as plt
import HitranLine as ht
import HitranID as id

# Sensitivity of global temperature to emissivity change:
# "Thin one-layer" atmospheric model:
#
# Energy Absorbed (short-wave radiation) = Energy Emitted to space (black-body)
#
# a*P = (1-e_a)*s*T_s^4 + e_a*s*T_a^4
#
# 	where 
#		a = Fraction of incoming short-wave radiation absorbed
#		P = power from the Sun
#		e_a = emissivity of the atmosphere
#		e_s = emissivity of the earth surface
# 		s = Stefan-Boltzman constant
#		T_s = surface temperature of Earth
#		T_a = temperature of atmosphere
#
#	The critical "feedback" equation for black body radiation (bbr) is:
#	Surface bbr = downward atm bbr + upward atm bbr
#
#	e_s*s*T_s^4 = e_a*s*T_a^4 + e_a*s*T_a^4
#
# 	That is,  e_a*s*T_a^4 = 0.5*e_a*s*T_s^4
#   Using this in the first equation,
#		T_s^4 = a*P/(1-e_a+0.5*e_s)
#   Remember T0^4 = a*P/s, so 
#		(Ts/T0)^4 = 1/(1-e_a+0.5*e_s) = 2/(2-e_a) (if e_a=e_s)
#
#	The temperature sensitivity to emissivity changes is as follows:
#		If R = T_s/T0, then delta(R) = (0.25*(2^1/4/(2-e)^-5/4)*delta(e) ~ (2^(1/4)/4)d(e) 
#		delta(R) ~ 0.3 d(e) 
#	So for a 1% change in d(e), d(T_s/T0) ~ 0.3e-3. At T0 ~ 300K, d(T_s)~ 0.9 degrees K
#   I get about a 0.5% change in e for 2x the CO2 increase, or a delta T of ~ 0.45 C 
#	This is the right order of magnitude compared to the measured value of ~0.7 C for a
#	a 130 ppm CO2 change (about 50% increase in CO2, not 100%) 
# 	
#	Water vapor feedback makes e_a = e_a(T)
#	We can use the Hitran data to get the change in emissivity at a given water vapor
# 	pressure, and then use the Antione equation to model the amount of water vapor
#	as a function of temperature, so then get the emissivity at a given temperature 
#	

LineData={}

T=296 # K
h=6.626e-34 # J.s
c = 3e8 # m/s
kB = 1.38e-23 # J/K
hc = 1.99e-25 # J.m
Patm = 1e5 # Pa

# Planck distribution, input is wavenumber ( cm-1)
# Units are W/m3/Sr
def B(x,T):
	arg=hc*x*100/(kB*T)
	C = 2*hc*c*1e10*np.power(x,5.)
	return C/(np.exp(arg)-1)

# the total line width at a given pressure and temperature
# just use gamma_self for a quick estimate at sea level
def gamma(htl,p,T):
	return np.power(296./T,htl.n_air)*(htl.gamma_air*(1-p) + htl_gamma_self*p)

# quick estimate of Lorenz line 
def f0(x,nu,g):
	return g/(np.pi*(g*g + (x-nu)*(x-nu)))
	
# complete linewidth function
def f(x,htl,p,T):
	g = gamma(htl,p,T)
	n = htl.nu + htl.delta_air*p
	return f0(x,n,g)

def AntoineVaporPressure(T):
	# Antoine equation
	Aa=8.07
	Ba=1730.63
	Ca=233.426
	Tc=T-273
	return 1000.*np.power(10.,Aa-Ba/(Ca+Tc))/7.5 # in Pa
	
# read HITRAN line data in, organize by chemical species and isotope
sys.stderr.write("Reading from " + sys.argv[1])
sys.stderr.flush()
count=0
printcount=50000 
with open(sys.argv[1]) as f:
	for line in f:
		newLine = ht.HitranLine(line)
		if newLine.ID in id.HitranID.keys():
			key=id.HitranID[newLine.ID]+"-"+str(newLine.Isotope)
			if key in LineData.keys():
				LineData[key].append(newLine)
			else:
				LineData[key]=[newLine]
		else:
			print("Error - unknown ID: " + newLine.ID )
		count=count+1
		if count > printcount:
			count=0
			sys.stderr.write(".")
			sys.stderr.flush()
			
print("\n")
print("Plotting...")
for key in LineData.keys():
	print(key)
	x=[]
	y=[]
	for hLine in LineData[key]:
		x.append(hLine.nu)
		y.append(hLine.Sw)
#		print(','.join([str(hLine.nu),str(hLine.Sw),str(hLine.A),str(hLine.g_air),str(hLine.g_self)]))
	plt.plot(x,y,'.',ms=2,label=key)

# plot vs wavenumber
x_start=100
x_end=3000
x_delta=.1 

# calculate black-body distribution
xl=np.arange(x_start,x_end,x_delta)
b = B(xl,T)
bn = b/np.amax(b)
ave_bn=np.sum(bn)/len(bn)
	
plt.legend()	
plt.yscale('log')
plt.ylim([1e-27,1e-17])
plt.plot(xl,1e-17*bn,label="Black Body")
plt.xlabel("nu [cm-1]")
plt.ylabel("S [cm-1/atoms/cm2]")
#plt.xlim(x_start,x_end)
plt.show()

line_tail=20. # anything farther than 10 lw away ignore
S_threshold=1e-25 # cm-1/mol/cm2

molecules_per_cm3=2.53e19 # at STP
atm_thickness=10 # km

Percent_Humidity=0.5
P_H2O=Percent_Humidity*AntoineVaporPressure(T) # in Pa
P_CO2=40. # Pa, 400 ppm ~= 40 Pa
P_CH4=0.18 # Pa, 1.8 ppm ~= .18 Pa

F_H2O=P_H2O/Patm # fraction of molecules in 1 atm of gas
F_CO2=P_CO2/Patm# fraction of molecules in 1 atm of gas
F_CH4=P_CH4/Patm # fraction of molecules in 1 atm of gas

FPressure = {
"H2O-1":F_H2O,
"CO2-1":F_CO2,
"CH4-1":F_CH4
}

print("Plotting spectra....")


# fractional change in nominal pressure
pRange=np.arange(1,2,1)

# use Antione equation for H20
TRange=np.arange(270,301,10)

# change this between pRange or TRange for press or temp loops
useRange = TRange
useNom=np.empty(len(useRange))
useNom.fill(1)

FPressure = {
"H2O-1":Percent_Humidity*AntoineVaporPressure(TRange)/Patm,
# "H2O-1":F_H2O*pRange,
"CO2-1":F_CO2*useNom,
"CH4-1":F_CH4*useNom
}

# change this between pRange or TRange for press or temp loops
useRange = TRange

# loop through pressure values for a given species
for pIndex in range(len(useRange)):
	y=np.empty(len(xl))
	total=np.empty(len(xl))
	total.fill(0)
	for key in LineData.keys():
		if key in FPressure.keys():
			fp=FPressure[key][pIndex]
			print(key + " fractional pressure=" + str(fp))
		else:
			print("Didn't find " + key + " in partial pressures")
			continue
		y.fill(0)
		start_index=0
		xindex=0
		# TODO: make this a loop in Hitran Lines, not wavenumber
		for x,xindex in zip(xl,range(len(xl))):
			kappa=0
			# only calculate for lines nearby and at high enough amplitude
			set_start=False
			for index in range(start_index,len(LineData[key])):
				hLine=LineData[key][index]
	#			print("x="+str(x)+" : nu="+str(hLine.nu)+" : Sw="+str(hLine.Sw))
				if hLine.nu-x > line_tail:
					break
	#			print("nu="+str(hLine.nu)+": Sw="+str(hLine.Sw))
				if x-hLine.nu < line_tail:
					if set_start==False:
						start_index=index
						set_start=True
					if hLine.Sw > S_threshold: 
						kappa = kappa+(hLine.Sw*f0(x,hLine.nu,hLine.gamma_self))
	#		print("x= " + str(x) + ": count=" + str(count) + ": start_index=" + str(start_index))
			y[xindex]=fp*kappa*molecules_per_cm3*1e5*atm_thickness # in km-1
		total=total+y
		Trans=np.exp(-y)
#		plt.plot(xl,Trans,ms=2,label=key)
	#plt.plot(wavelength,np.convolve(np.exp(-total),kernel,'same'),label="Total",ms=3)	
	T_total=np.exp(-total)
	plt.plot(xl,T_total,label="Total, R="+str(useRange[pIndex]),ms=3)	
	# something like emissivity, black-body weighted
	e_total=np.sum((1-T_total)*bn)/(len(T_total)*ave_bn)
	print("Range="+str(useRange[pIndex])+": Average e="+str(e_total))
	

plt.plot(xl,bn,label="Black-body",ms=3)	

plt.legend()	
#plt.yscale('log')
#plt.ylim([1e-27,1e-17])
plt.show()	

