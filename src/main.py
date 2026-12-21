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
Controller1 = Controller(PRIMARY)
Controller2 = Controller(PARTNER)


# Motors
LeftFront = Motor(Ports.PORT1, False)
LeftMid = Motor(Ports.PORT2, False)
LeftRear = Motor(Ports.PORT3, False)
RightFront = Motor(Ports.PORT11, True)
RightMid = Motor(Ports.PORT12, True)
RightRear = Motor(Ports.PORT13, True)


# Motor Groups
LeftDrive = MotorGroup(LeftFront, LeftMid, LeftRear)
RightDrive = MotorGroup(RightFront, RightMid, RightRear)


# Motor Config
LeftDrive.set_stopping(BRAKE)
RightDrive.set_stopping(BRAKE)
LeftDrive.set_max_torque(100, PERCENT)
RightDrive.set_max_torque(100, PERCENT)


# Vars
StickInput = {}
Axes = [Controller1.axis1, Controller1.axis2, Controller1.axis3, Controller1.axis4]
Driver = ""


#Functions
def DriverSwitch(): # Switch between drivers
    global Driver
    if Controller1.buttonA.pressing():
        Driver = "Saiji"
    elif Controller1.buttonB.pressing():
        Driver = "Liam"

def RightDrivetrain(Volts): # Right drivetrain velocity
    RightDrive.set_velocity(Volts, VOLT)

def LeftDrivetrain(Volts): # Left drivetrain velocity
    LeftDrive.set_velocity(Volts, VOLT)

def Input(): # Read controller joystick positions
    for i in range(1,5):
        if Axes[i-1].position() < 2.5 and Axes[i-1].position() > -2.5: # Deadzone
            StickInput[i] = 0
        else:
            StickInput[i] = Axes[i-1].position()
    return VoltageCurve(StickInput)

def VoltageCurve(stick_input): # Calculate left and right percentages from joystick positions
    LeftPercent = (stick_input[3] + stick_input[1]) /100
    RightPercent = (stick_input[3] - stick_input[1])/100
    if Driver == "Saiji": # My personal curve for driving
        # Mid-speed sensitivity
        LeftCurve = 0.15 * LeftPercent + 0.45 * math.cbrt(LeftPercent) + 0.4 * (LeftPercent ** 9)
        RightCurve = 0.15 * RightPercent + 0.45 * math.cbrt(RightPercent) + 0.4 * (RightPercent ** 9)
    elif Driver == "Liam": # Liam's personal curve for driving
        # Low-speed sensitivity
        LeftCurve = 0.35 * LeftPercent + 0.65 * (LeftPercent ** 3) 
        RightCurve = 0.35 * RightPercent + 0.65 * (RightPercent ** 3)
    #Apply curves to drivetrain
    LeftDrivetrain(LeftCurve * 12)
    RightDrivetrain(RightCurve * 12)


#Drive code
while True:
    Input()
