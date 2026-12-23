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
import math

# Core VEX Components
Brain=Brain()
Controller1 = Controller(PRIMARY)
Controller2 = Controller(PARTNER)
<<<<<<< HEAD

=======
>>>>>>> e7094bd39714d88ba4556e860a41046ca833ef3e

# Motors
LeftFront = Motor(Ports.PORT1, False)
LeftMid = Motor(Ports.PORT2, False)
LeftRear = Motor(Ports.PORT3, False)
RightFront = Motor(Ports.PORT11, True)
RightMid = Motor(Ports.PORT12, True)
RightRear = Motor(Ports.PORT13, True)


# Motor Groups
LeftDrive = (LeftFront, LeftMid, LeftRear) # Manucally defined tuples for loops
RightDrive = (RightFront, RightMid, RightRear)


# Motor Config
for motor in LeftDrive:
    motor.set_stopping(HOLD)
    motor.set_max_torque(100, PERCENT) # Set torque to 100% for left motors
for motor in RightDrive:
    motor.set_stopping(HOLD)
    motor.set_max_torque(100, PERCENT) # Set torque to 100% for right motors


# Vars
StickInput = {}
Axes = (Controller1.axis1, Controller1.axis2, Controller1.axis3, Controller1.axis4) # Right X, Right Y, Left Y, Left X
Driver = "Liam"
Overdrive = False
OverDrivePreviousState = False
DriverSwitchPreviousState = False
LeftCurrentPercentage = 0
RightCurrentPercentage = 0
AccelerationRate = 12 # Maximum change in volts per second
DecelerationRate = 24 # Maximum change in volts per second


#Functions
def OverdriveSwitch(): # Switch between overdrive and normal drive
    global Overdrive, OverDrivePreviousState, LeftCurrentPercentage, RightCurrentPercentage, Driver
    OverDriveState = Controller1.buttonDown.pressing() # Check if button is being held
    if OverDriveState and not OverDrivePreviousState: # If the button is being held and it wasn't being held in the last loop iteration
        if not Overdrive: # Enabling overdrive
            if Driver == "Saiji":
                LeftCurrentPercentage /= 0.9 # Save current percentage to prevent mismatch speed quirks
                RightCurrentPercentage /= 0.9 
            elif Driver == "Liam":
                LeftCurrentPercentage /= 0.8 # Divide to rematch the voltage curve math to the actual speed
                RightCurrentPercentage /= 0.8
        if Overdrive: # Disabling overdrive
            if Driver == "Saiji":
                LeftCurrentPercentage *= 0.9 # Save current percentage to prevent mismatch speed quirks
                RightCurrentPercentage *= 0.9 
            elif Driver == "Liam":
                LeftCurrentPercentage *= 0.8 # Multiply to rematch the actual speed to the voltage curve math
                RightCurrentPercentage *= 0.8
        Overdrive = not Overdrive
    OverDrivePreviousState = OverDriveState # Store the state of the button for the next loop iteration

def DriverSwitch(): # Switch between drivers
    global Driver, LeftCurrentPercentage, RightCurrentPercentage, DriverSwitchPreviousState
    ButtonPressed = Controller1.buttonLeft.pressing() # Check if button is being held
    if ButtonPressed and not DriverSwitchPreviousState: # If the button is being held and it wasn't being held in the last loop iteration
        if Driver == "Saiji": # Switch to Liam
            Driver = "Liam"
        elif Driver == "Liam": # Switch to Saiji
            Driver = "Saiji"
        LeftCurrentPercentage = 0 # Reset current percentages to allow driver switching during overdrive
        RightCurrentPercentage = 0 
    DriverSwitchPreviousState = ButtonPressed # Store the state of the button 

def DriveConfig(Side,Volts): # Drivetrain velocity
    if Overdrive: # Max out motor voltage if overdrive is enabled
        if Driver == "Saiji": 
            Volts /= 0.9 # Cancel out the 0.9 multiplier in the voltage curve math
        elif Driver == "Liam":
            Volts /= 0.8 # Cancel out the 0.8 multiplier in the voltage curve math
    if Side == "Left": 
        for motor in LeftDrive:
            motor.spin(FORWARD, Volts, VOLT) #spin the left motors at the specified voltage
    elif Side == "Right": 
        for motor in RightDrive:
            motor.spin(FORWARD, Volts, VOLT) #spin the right motors at the specified voltage

def Input(): # Read controller joystick positions
    for axis in range(1,5):
        Position = Axes[axis-1].position() # Get the position of the joystick axis
        if abs(Position) < 2.5: # Deadzone
            StickInput[axis] = 0
        else:
            StickInput[axis] = Position #Save positions to dictionary
    #Call all event functions
    DriverSwitch() 
    OverdriveSwitch()
    VoltageCurve(StickInput) # Call VoltageCurve after DriverSwitch and OverDriveSwitch to update math faster

def VoltageCurve(stick_input): # Calculate left and right percentages from joystick positions
    global LeftCurrentPercentage, RightCurrentPercentage
    LeftRawPercentage = (stick_input[3] + stick_input[1]*0.8) /100 # Multiply by 0.8 to reduce turning sensitivity
    RightRawPercentage  = (stick_input[3] - stick_input[1]*0.8)/100
    # Normalize percentages to ensure they don't exceed 100%
    MaxInput = max(1, abs(LeftRawPercentage), abs(RightRawPercentage)) #Calculate the raw percentage
    LeftRawPercentage /= MaxInput #Normalize the raw percentage to within the range of -1 to 1
    RightRawPercentage /= MaxInput
    # Apply voltage curve math based on driver
    if Driver == "Saiji":
        LeftDriveSpeedPercentage, RightDriveSpeedPercentage = SaijiCurveFunction(LeftRawPercentage, RightRawPercentage)
    elif Driver == "Liam": 
        LeftDriveSpeedPercentage, RightDriveSpeedPercentage = LiamCurveFunction(LeftRawPercentage, RightRawPercentage)
    # Call the function to apply the acceleration multiplier
    LeftCurrentPercentage = AccelerationMultiplier(LeftCurrentPercentage,LeftDriveSpeedPercentage)
    RightCurrentPercentage = AccelerationMultiplier(RightCurrentPercentage,RightDriveSpeedPercentage)
    #Call function to apply voltage output to motors
    DriveConfig("Left",LeftCurrentPercentage * 12) # Multiply by 12 to convert percentage to volts
    DriveConfig("Right",RightCurrentPercentage * 12)

def SaijiCurveFunction(LeftPercent, RightPercent): # My personal voltage curve for driving
    # Mid-speed sensitivity, capped at 10.8v
    LeftDriveSpeedPercentage = (0.15 * LeftPercent + 0.45 * math.cbrt(LeftPercent) + 0.4 * (LeftPercent ** 9)) * 0.9 
    RightDriveSpeedPercentage = (0.15 * RightPercent + 0.45 * math.cbrt(RightPercent) + 0.4 * (RightPercent ** 9)) * 0.9
    return LeftDriveSpeedPercentage, RightDriveSpeedPercentage

def LiamCurveFunction(LeftPercent, RightPercent): # Liam's personal voltage curve for driving
    # Low-speed sensitivity, capped at 9.6v
    LeftDriveSpeedPercentage = (0.35 * LeftPercent + 0.65 * (LeftPercent ** 3)) * 0.8
    RightDriveSpeedPercentage = (0.35 * RightPercent + 0.65 * (RightPercent ** 3)) * 0.8
    return LeftDriveSpeedPercentage, RightDriveSpeedPercentage

def AccelerationMultiplier(CurrentPercentage, GoalPercentage): # Apply the acceleration multiplier for the voltage curve math
    if Overdrive: # Skip acceleration multiplier if overdrive is enabled
        return GoalPercentage 
    if CurrentPercentage * GoalPercentage < 0: # Check if the current and goal percentages are opposite signs, reversal case
        MaxChange = DecelerationRate * 0.01/12 # Convert to voltage percentage per iteration
        if abs(CurrentPercentage) <= MaxChange: # Check if the goal percentage can be reached in one iteration
            return 0 
        return CurrentPercentage - math.copysign(MaxChange, CurrentPercentage) # Decelerate to 0 before accelerating in the opposite direction
    elif abs(GoalPercentage) > abs(CurrentPercentage): # Acceleration or deceleration rate
        MaxChange = AccelerationRate * 0.01/12
    else:
        MaxChange = DecelerationRate * 0.01/12
    Difference = GoalPercentage - CurrentPercentage # Calculate the difference between the goal and current percentage
    if abs(Difference) <= MaxChange: # Checks if the difference can be reached in one iteration
        return GoalPercentage 
    return CurrentPercentage + math.copysign(MaxChange, Difference) # Accelerate or decelerate towards the goal percentage

# Motors
LeftFront = Motor(Ports.PORT1, False)
LeftMid = Motor(Ports.PORT2, False)
LeftRear = Motor(Ports.PORT3, False)
RightFront = Motor(Ports.PORT11, True)
RightMid = Motor(Ports.PORT12, True)
RightRear = Motor(Ports.PORT13, True)


# Motor Groups
LeftDrive = (LeftFront, LeftMid, LeftRear) # Manucally defined tuples for loops
RightDrive = (RightFront, RightMid, RightRear)


# Motor Config
LeftFront.set_stopping(BRAKE) # Not Needed, just for peace of mind
LeftFront.set_max_torque(100, PERCENT)
LeftFront.set_velocity(100, PERCENT)
LeftMid.set_stopping(BRAKE)
LeftMid.set_max_torque(100, PERCENT)
LeftMid.set_velocity(100, PERCENT)
LeftRear.set_stopping(BRAKE)
LeftRear.set_max_torque(100, PERCENT)
LeftRear.set_velocity(100, PERCENT)
RightFront.set_stopping(BRAKE)
RightFront.set_max_torque(100, PERCENT)
RightFront.set_velocity(100, PERCENT)
RightMid.set_stopping(BRAKE)
RightMid.set_max_torque(100, PERCENT)
RightMid.set_velocity(100, PERCENT)
RightRear.set_stopping(BRAKE)
RightRear.set_max_torque(100, PERCENT)
RightRear.set_velocity(100, PERCENT)    


# Vars
StickInput = {}
Axes = (Controller1.axis1, Controller1.axis2, Controller1.axis3, Controller1.axis4)
Driver = "Liam"
Overdrive = False
OverDrivePreviousState = False
LeftCurrentPercentage = 0
RightCurrentPercentage = 0
AccelerationRate = 12 # Maximum change in volts per second
DecelerationRate = 24 # Maximum change in volts per second

#Functions
def OverdriveSwitch(): # Switch between overdrive and normal drive
    global Overdrive, OverDrivePreviousState
    OverDriveState = Controller1.buttonX.pressing() # Check if button is being held
    if OverDriveState and not OverDrivePreviousState: # If the button is being held and it wasn't being held in the last loop iteration
        Overdrive = not Overdrive
    OverDrivePreviousState = OverDriveState # Store the state of the button for the next loop iteration

def DriverSwitch(): # Switch between drivers
    global Driver
    if Controller1.buttonA.pressing():
        Driver = "Saiji"
    elif Controller1.buttonB.pressing():
        Driver = "Liam"

def DriveConfig(Side,Volts): # Drivetrain velocity
    if Overdrive: # Max out motor voltage if overdrive is enabled
        if Driver == "Saiji": 
            Volts = Volts / 0.9 # Cancel out the 0.9 multiplier in the voltage curve math
        elif Driver == "Liam":
            Volts = Volts / 0.8 # Cancel out the 0.8 multiplier in the voltage curve math
    if Side == "Left": 
        for Motor in LeftDrive:
            Motor.spin(FORWARD, Volts, VOLT) #spin the left motors at the specified voltage
    elif Side == "Right": 
        for Motor in RightDrive:
            Motor.spin(FORWARD, Volts, VOLT) #spin the right motors at the specified voltage

def Input(): # Read controller joystick positions
    for i in range(1,5):
        if Axes[i-1].position() < 2.5 and Axes[i-1].position() > -2.5: # Deadzone
            StickInput[i] = 0
        else:
            StickInput[i] = Axes[i-1].position() #Save positions to dictionary
    #Call all event functions
    DriverSwitch() 
    OverdriveSwitch()
    VoltageCurve(StickInput) # Call VoltageCurve after DriverSwitch and OverDriveSwitch to update math faster

def VoltageCurve(stick_input): # Calculate left and right percentages from joystick positions
    global LeftCurrentPercentage, RightCurrentPercentage
    LeftRawPercentage = (stick_input[1] + stick_input[3]*0.8) /100 # Multiply by 0.8 to reduce turning sensitivity
    RightRawPercentage  = (stick_input[1] - stick_input[3]*0.8)/100
    # Normalize percentages to ensure they don't exceed 100%
    MaxInput = max(1, abs(LeftRawPercentage), abs(RightRawPercentage)) #Calculate the raw percentage
    LeftRawPercentage /= MaxInput #Normalize the raw percentage to within the range of -1 to 1
    RightRawPercentage /= MaxInput
    # Apply voltage curve math based on driver
    if Driver == "Saiji":
        LeftDriveSpeedPercentage, RightDriveSpeedPercentage = SaijiCurveFunction(LeftRawPercentage, RightRawPercentage)
    elif Driver == "Liam": 
        LeftDriveSpeedPercentage, RightDriveSpeedPercentage = LiamCurveFunction(LeftRawPercentage, RightRawPercentage)
    # Call the function to apply the acceleration multiplier
    LeftCurrentPercentage = AccelerationMultiplier(LeftCurrentPercentage,LeftDriveSpeedPercentage)
    RightCurrentPercentage = AccelerationMultiplier(RightCurrentPercentage,RightDriveSpeedPercentage)
    #Call function to apply voltage output to motors
    DriveConfig("Left",LeftCurrentPercentage * 12) # Multiply by 12 to convert percentage to volts
    DriveConfig("Right",RightCurrentPercentage * 12)

def SaijiCurveFunction(LeftPercent, RightPercent): # My personal voltage curve for driving
    # Mid-speed sensitivity, capped at 10.8v
    LeftDriveSpeedPercentage = (0.15 * LeftPercent + 0.45 * math.cbrt(LeftPercent) + 0.4 * (LeftPercent ** 9)) * 0.9 
    RightDriveSpeedPercentage = (0.15 * RightPercent + 0.45 * math.cbrt(RightPercent) + 0.4 * (RightPercent ** 9)) * 0.9
    return LeftDriveSpeedPercentage, RightDriveSpeedPercentage

def LiamCurveFunction(LeftPercent, RightPercent): # Liam's personal voltage curve for driving
    # Low-speed sensitivity, capped at 9.6v
    LeftDriveSpeedPercentage = (0.35 * LeftPercent + 0.65 * (LeftPercent ** 3)) * 0.8
    RightDriveSpeedPercentage = (0.35 * RightPercent + 0.65 * (RightPercent ** 3)) * 0.8
    return LeftDriveSpeedPercentage, RightDriveSpeedPercentage

def AccelerationMultiplier(CurrentPercentage, GoalPercentage): # Apply the acceleration multiplier for the voltage curve math
    if Overdrive:
        return GoalPercentage # Skip acceleration multiplier if overdrive is enabled
    if GoalPercentage > CurrentPercentage: # Acceleration or deceleration rate
        MaxChange = AccelerationRate * 0.01/12 # Convert to voltage percentage per iteration
    elif GoalPercentage < CurrentPercentage:
        MaxChange = DecelerationRate * 0.01/12 # Convert to voltage percentage per iteration
    Difference = GoalPercentage - CurrentPercentage # Calculate the difference between the goal and current percentage
    if abs(Difference) <= MaxChange: # Checks if the difference can be reached in one iteration
        return GoalPercentage 
    elif Difference > 0: # Check if it needs to accelerate or decelerate
        return CurrentPercentage + MaxChange #Accelerate
    elif Difference < 0:
        return CurrentPercentage - MaxChange #Decelerate
    else:
        return CurrentPercentage # Voltage stays 0 at 0 input
        
#Run the program
while True:
    Input()
    wait(10, MSEC) # Wait to prevent loop from running too fast