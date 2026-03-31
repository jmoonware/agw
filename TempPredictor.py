import numpy as np
import matplotlib.pyplot as plt

# model of atmospheric emissivity, with water vapor function of T
# Parameters derived from Hitran modeling
def e_a(CO2,T):
	return  0.8*(1+0.005*(CO2-200)/200 + 0.006557*(T-270))

def e_a0(CO2):
	return  0.8*(1+0.005*(CO2-200)/200)

# simple root finder that looks for Y zero crossings and linearly interpolates the crossing
def findZero(X,Y):
	if len(X)!=len(Y):
		raise ValueError("findZero: Argument lengths must match")
	if len(X) < 2:
		raise ValueError("findZero: need at least two points")
	x=X[0]
	for index in range(len(X)-1):
		if(Y[index]*Y[index+1]<=0): # zero cross
			dY=Y[index+1]-Y[index]
			if(dY!=0):
				x=X[index]-Y[index]*(X[index+1]-X[index])/dY
	return(x)
	
T = np.arange(200,350,1)

a=0.325 # average albedo of Earth
P=1.3e3 # W/m2
sigma = 5.7e-8 # W/m2/K4

T_0=np.power(0.5*a*P/sigma,0.25)
T0 = T_0*np.ones(len(T))

# plot actual temperature
T_a = 273+14 # observered earth temp
plt.plot((T_a,T_a),(0.8*T_0,T_0),'-')

CO2 = np.arange(200,500,100) # ppm

plt.plot(T,T0,label="Black Body T")

# Don't really need to do zero cross calc here as e0 is independent of T 
# So it isn't transcendental; T = T0/pow((1-e/2),1/4)
for c in CO2:
	plt.plot(T,T*np.power(1-0.5*e_a0(c),0.25),label="T, CO2="+str(c)+", No H20")
	print(str(c)+", "+str(findZero(T,T*np.power(1-0.5*e_a0(c),0.25)-T0)))

# The T-dependent emissivity needs transcendental solution
for c in CO2:
	plt.plot(T,T*np.power(1-0.5*e_a(c,T),0.25),label="T, CO2="+str(c))
	print(str(c)+", "+str(findZero(T,T*np.power(1-0.5*e_a(c,T),0.25)-T0)))

plt.ylabel("f(T)")
plt.xlabel("T")
plt.title("Solve for y crossing T0")
plt.legend(loc='upper left')
plt.show()


