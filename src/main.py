# ---------------------------------------------------------------------------- #
#                                                                              #
# 	Module:       main.py                                                      #
# 	Author:       Saiji Beyer                                                  #
# 	Created:      12/15/2026, 11:55:02 PM                                      #
# 	Description:  V5 project                                                   #
#                                                                              #
# ---------------------------------------------------------------------------- #

# Imports
from vex import *
from time import sleep

# Core VEX Components
Brain=Brain()
Controller1 = Controller()

# Motors
LeftFront = Motor(Ports.PORT1, False)
LeftMid = Motor(Ports.PORT2, False)
LeftRear = Motor(Ports.PORT3, False)
RightFront = Motor(Ports.PORT11, True)
RightMid = Motor(Ports.PORT12, True)
RightRear = Motor(Ports.PORT13, True)

# Motor Groups
RightDrive = MotorGroup(RightFront, RightMid, RightRear)
LeftDrive = MotorGroup(LeftFront, LeftMid, LeftRear)

# Vars
StickInput = {}
Axes = [Controller1.axis1, Controller1.axis2, Controller1.axis3, Controller1.axis4]

#Functions
def RightVelocity(Velocity): # Right drivetrain velocity
    RightDrive.set_velocity(Velocity, PERCENT)

def LeftVelocity(Velocity): # Left drivetrain velocity
    LeftDrive.set_velocity(Velocity, PERCENT)

def Drive():
    LeftDrive.spin(FORWARD)
    RightDrive.spin(FORWARD)
    sleep(0.01) 

def VeloMath(stick_input): # Calculate left and right velocities from joystick positions
    LeftVelocity(stick_input[1]  - stick_input[3])
    RightVelocity(stick_input[1]  + stick_input[3])

def Input(): # Read controller joystick positions
    for i in range(1,5):
        StickInput[i] = Axes[i-1].position()
    return VeloMath(StickInput)



#Drive code
while True:
    Input()
    Drive()
