#import necessary modules
from sensor_library import *
from gpiozero import Buzzer, Motor, PWMOutputDevice
import time
import math

#initalize output and sensor devices
buzzer_object = Buzzer(27)
fsr_1 = Force_Sensing_Resistor(0)
fsr_2 = Force_Sensing_Resistor(1)
motor1 = Motor(forward = 20, backward = 16)
motor1pwm = PWMOutputDevice(23)
motor1.stop()
motor2 = Motor(forward = 14, backward = 15)
motor2pwm = PWMOutputDevice(24)
motor2.stop()

#declare constants
pwmConst = 1/255
cooldown = False
baseline = 20
chopTime = 1
sensorFreq = 0.2

#moves over items in a list, removes last element and replaces first element with empty item
def shiftList(list):
    list = ["empty"] + list[:-1]
    return(list)

#returns standard deviation of a list of floats, returns None if any item in list is "empty"
def stDev(list):
    listSum = 0
    for num in list:
        if num == "empty":
            return(None)
        listSum += num
    mean = listSum / len(list)
    stDev = 0
    for num in list:
        stDev += (num - mean)**2
    stDev = (stDev / (len(list) - 1)) ** 0.5
    return(round(stDev, 2))

#returns mean of a list of floats, returns None if any item in list is "empty"
def avg(list):
    sum = 0
    for item in list:
        if item == "empty":
            sum = None
            return(None)
        sum += item
    avg = sum / len(list)
    return(round(avg, 2))

#buzzes exponentially quicker, used for warning before cut
def expBuzzer(buzzNum, initial, rate):
    for i in range(buzzNum):
        buzzer_object.on()
        time.sleep(0.1)
        buzzer_object.off()
        interval = initial * math.exp(-rate * i)
        time.sleep(interval)

#quickly buzzes once, used for confirming chop cooldown over
def activeBuzz():
    for i in range(2):
        buzzer_object.on()
        time.sleep(0.1)
        buzzer_object.off()

#create lists to store last 10 readings for each FSR
force1List = []
force2List = []
for i in range(10):
    force1List.append("empty")
    force2List.append("empty")
    
while True:
    try:
        #take reading from FSR 1, then compute average and standard deviation of last 10 readings
        force1List[0] = fsr_1.force_raw()
        force1Avg = avg(force1List)
        stDev1 = stDev(force1List)

        #take reading from FSR 2, then compute average and standard deviation of last 10 readings
        force2List[0] = fsr_2.force_raw()
        force2Avg = avg(force2List)
        stDev2 = stDev(force2List)

        #interval between readings
        time.sleep(sensorFreq)

        #display FSR averages and standard deviation
        print("FSR 1 average (last 10 readings): " + str(force1Avg) + " - STDEV: " + str(stDev(force1List)))
        print("FSR 2 average (last 10 readings): " + str(force2Avg) + " - STDEV: " + str(stDev(force2List)))

        #move the list forward in preparation for the next reading
        force1List = shiftList(force1List)
        force2List = shiftList(force2List)

        #proceed to next reading if less than 10 readings available
        if force1Avg == None or force2Avg == None:
            continue

        #check if chop cooldown is still active       
        if cooldown == True:
            #if both FSR averages are below the baseline with a small standard deviation, disable cooldown and notify user
            if force1Avg < baseline and force2Avg < baseline and stDev1 < 5 and stDev2 < 5:
                cooldown = False
                activeBuzz()
            else:
            #proceed to next reading above conditions are not met
                continue

        #if both FSR averages are above the baseline with a small standard deviation, activate cutting mechanism
        if force1Avg > baseline and stDev1 < 5 and force2Avg > baseline and stDev2 < 5:
            print("Constant force detected. Proceeding to cut.")
            #warning buzzer
            expBuzzer(20, 1, 0.5)
            #set voltages of the motors proportional to the amount of force sensed on each FSR accordingly
            motor1pwm.value = pwmConst * force1Avg
            motor2pwm.value = pwmConst * force2Avg
            #make both motors go forward and backward for equal amount of time
            motor1.forward()
            motor2.forward()
            time.sleep(chopTime) 
            motor1.backward()
            motor2.backward()    
            time.sleep(chopTime)
            motor1.stop()
            motor2.stop()
            #activate cooldown and display confirmation of chop
            cooldown = True
            print("Sucessfully cut with a speed of " + str(round(motor1pwm.value, 2)) + " and " + str(round(motor2pwm.value, 2)) + ".")

        #if FSR 1 is above baseline and both FSR averages have a small standard deviation, activate cutting mechanism
        elif force1Avg > baseline and stDev1 < 5 and stDev2 < 5:
            print("Constant force detected. Proceeding to cut.")
            #warning buzzer
            expBuzzer(20, 1, 0.5)
            #set voltage of motor 1 proportional to amount of force sensed on FSR 1
            motor1pwm.value = pwmConst * force1Avg
            #make motor 1 go forward and backward for equal amount of time
            motor1.forward()
            time.sleep(chopTime)
            motor1.backward()
            time.sleep(chopTime)
            motor1.stop()
            #activate cooldown and display confirmation of chop
            cooldown = True
            print("Sucessfully cut with a speed of " + str(round(motor1pwm.value, 2)) + ".")

        #if FSR 2 is above baseline and both FSR averages have a small standard deviation, activate cutting mechanism
        elif force2Avg > baseline and stDev1 < 5 and stDev2 < 5:
            print("Constant force detected. Proceeding to cut.")
            #warning buzzer
            expBuzzer(20, 1, 0.5)
            #set voltage of motor 2 proportional to amount of force sensed on FSR 2
            motor2pwm.value = pwmConst * force2Avg
            #make motor 2 go forward and backward for equal amount of time
            motor2.forward()
            time.sleep(chopTime)
            motor2.backward()
            time.sleep(chopTime)
            motor2.stop()
            #activate cooldown and display confirmation of chop
            cooldown = True
            print("Sucessfully cut with a speed of " + str(motor2pwm.value) + ".")
            
    except KeyboardInterrupt:
        #terminate program if CTRL-C
        print("Shutting down. Goodbye!")
        exit(0)

    

    
    


    
        
