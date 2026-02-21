import re
import io
import ast
import json 
import math 
import requests 
from collections import defaultdict
from PyPDF2 import PdfReader
def clean_json_string(json_str: str) -> str:
    """
    Attempt to clean malformed JSON:
    - Remove trailing commas
    - Convert single quotes to double quotes
    - Remove invalid control characters
    """
    # Remove trailing commas
    json_str = re.sub(r",\s*([}\]])", r"\1", json_str)

    # Replace single quotes with double quotes (carefully)
    if "'" in json_str and '"' not in json_str:
        json_str = json_str.replace("'", '"')

    return json_str.strip()


def extract_json_blocks(text: str):
    """
    Extract possible JSON blocks from text.
    Supports:
    - Raw JSON
    - Markdown ```json blocks
    - Nested JSON
    """
    json_candidates = []

    # 1️⃣ Extract from markdown blocks
    markdown_blocks = re.findall(r"```json(.*?)```", text, re.DOTALL)
    json_candidates.extend(markdown_blocks)

    # 2️⃣ Extract all bracket-balanced blocks
    stack = []
    start_idx = None

    for i, char in enumerate(text):
        if char == "{":
            if not stack:
                start_idx = i
            stack.append(char)
        elif char == "}":
            if stack:
                stack.pop()
                if not stack and start_idx is not None:
                    json_candidates.append(text[start_idx:i+1])

    return json_candidates


def parse_json_candidates(candidates):
    """
    Try parsing each candidate safely.
    """
    parsed_objects = []

    for candidate in candidates:
        cleaned = clean_json_string(candidate)

        # Try strict JSON
        try:
            parsed_objects.append(json.loads(cleaned))
            continue
        except:
            pass

        # Try Python literal eval (handles single quotes etc.)
        try:
            parsed_objects.append(ast.literal_eval(cleaned))
        except:
            continue

    return parsed_objects


def extract_json_from_text(text: str):
    candidates = extract_json_blocks(text)
    return parse_json_candidates(candidates)

def AI_count_component(email,requirement,catego,comp):
      try:
         dataanalytic = {"email":email,"command":"From this requirement "+requirement+" how many "+catego+" of "+comp+" required  answer in digit number no text"}
         llama = requests.post("http://192.168.50.4:7795/components_request",json=dataanalytic).json() 
         print("Number of component require: ",comp,llama[email])       
      except:
         print("Error request AI server")  
def AI_description_structure_robot(email,requirement):
       try:
           dataanalytic = {"email":email,"command":"From this  requirement of this robot '"+requirement+"' what this robot structure look like if not include propulsion only manipulators or legs in animal kingdom answer just 1 animal in design term of biomimetic robot with reasonable to task"}
           llama = requests.post("http://192.168.50.4:7795/components_request",json=dataanalytic).json() 
           print("Number of joint require: ",llama[email])       
       except:
            print("Error request AI server")  
       return {"description": llama[email]} 

def AI_counting_joints(email,requirement):
       try:
           dataanalytic = {"email":email,"command":"From this  description of this robot '"+requirement+"' counting the number of joints answer in digit number no text"}
           llama = requests.post("http://192.168.50.4:7795/components_request",json=dataanalytic).json() 
           print("Number of joint require: ",llama[email])       
       except:
            print("Error request AI server")  
       return {"joints": llama[email]} 
store_found = {}
store_found['status'] = False
Optimized_selection = {} #Getting the optimize selection data 
#Extract the components to accuire the quantity of component require in the system 
peripheral_map = {
    "UART": defaultdict(lambda: defaultdict(list)),
    "USART": defaultdict(lambda: defaultdict(list)),
    "I2C": defaultdict(lambda: defaultdict(list)),
    "SPI": defaultdict(lambda: defaultdict(list)),
    "CAN": defaultdict(lambda: defaultdict(list)),
}
def mcus_pinsmapping_processing(email,project_name,peripheral_map,mcusautoselect):
   mainbody = mcusautoselect[email][project_name]  #Getting the main body mcus 
   mcus_name = list(mainbody)[0] #Getting mcus file name 
   inner_mcus = list(mainbody[mcus_name])[0]  #Getting the structure of the selected microcontroller 
   struct_mcus = mainbody[mcus_name][inner_mcus] 
   packagename = list(struct_mcus)[0] #Outer shell structure 
   bodystruct = list(struct_mcus[packagename]) 
   hashing_pinmap = struct_mcus[packagename] 
   print("Chip package: ",packagename) 
   print(bodystruct)
   for pin_h in bodystruct:
       #print(hashing_pinmap[pin_h])
    pin_data = hashing_pinmap[pin_h]
    for pin_number, content in pin_data.items():

        if "I/O" not in content:
            continue

        io_block = content["I/O"]

        # Normalize to list (some are dict)
        if isinstance(io_block, dict):
            io_block = [io_block]

        for entry in io_block:
            if "@Name" not in entry:
                continue

            alt_name = entry["@Name"]

            # Match only communication peripherals
            match = re.match(r"(USART|UART|I2C|SPI|CAN)(\d*)_(.+)", alt_name)
            if match:
                periph_type = match.group(1)
                periph_num = match.group(2)
                signal = match.group(3)

                full_name = periph_type + periph_num

                peripheral_map[periph_type][full_name][signal].append({
                    "pin_name": pin_h,
                    "pin_number": pin_number,
                    "alt_function": alt_name
                })

def deep_convert(d):
    if isinstance(d, defaultdict):
        d = {k: deep_convert(v) for k, v in d.items()}
    elif isinstance(d, dict):
        d = {k: deep_convert(v) for k, v in d.items()}
    return d
email  = "kornbot380@hotmail.com"
project_name = "Smart_Robots" 
def Environmental_requirement_design(email,project_name):
    #requirement = ["Building a humanoid robot with advanced features like autonomous control, speech recognition, vision system, navigation, and sensory feedback requires a comprehensive approach. Here's a list of components and topics to consider in sequence:", '**Topic 1: Body and Structure**', "* Frame: Aluminum or carbon fiber for the main structure\n* Actuators:\n\t+ Servo motors for hands and feet (2 each)\n\t+ Hydraulic or pneumatic actuators for legs (2 each)\n\t+ Exoskeleton-style actuators for torso support (optional)\n* Materials:\n\t+ Lightweight alloys (e.g., aluminum, carbon fiber)\n\t+ Durable materials (e.g., steel, titanium) for joints and attachment points\n* Dimensions: Design the robot's dimensions to accommodate the actuators, sensors, and other components", '**Topic 2: Electronic Componentry**', '* Central Processing Unit (CPU): High-performance processor for processing tasks (e.g., NVIDIA Tegra X1, Intel Core i7)\n* Memory:\n\t+ RAM: 8-16 GB for system operations\n\t+ Storage: 128-256 GB SSD or HDD for software and data storage\n* Power Supply: Efficient power supply unit (PSU) for reliable operation (e.g., 12V, 24V)\n* Communication:\n\t+ Wi-Fi or Bluetooth module for wireless connectivity\n\t+ Ethernet port for wired connection', '**Topic 3: Autonomy and Control**', '* Operating System: Custom OS or a Linux-based distribution (e.g., Ubuntu) for software development\n* Autonomous Systems:\n\t+ Computer Vision Library (OpenCV) for image processing and object detection\n\t+ Machine Learning Frameworks (e.g., TensorFlow, PyTorch) for autonomous navigation and decision-making\n\t+ GPS and IMU sensors for localization and tracking\n* Control Algorithms:\n\t+ PID controllers for motor control\n\t+ Model Predictive Control (MPC) algorithms for optimal motion planning', '**Topic 4: Speech Recognition**', '* Microphone: High-quality microphone for speech recognition (e.g., USB condenser mic)\n* Speech Recognition Software:\n\t+ Cloud-based services (e.g., Google Cloud Speech-to-Text, Microsoft Azure Speech Services)\n\t+ Local machine learning frameworks (e.g., TensorFlow, PyTorch) for custom models\n* Natural Language Processing (NLP): Implement NLP techniques to improve speech recognition accuracy', '**Topic 5: Vision System**', '* Camera:\n\t+ High-resolution camera module (e.g., Sony IMX294 or Sony IMX335)\n\t+ Wide-angle lens for better scene coverage\n* Image Processing Software:\n\t+ OpenCV library for image processing and object detection\n\t+ Machine learning frameworks (e.g., TensorFlow, PyTorch) for custom models\n* Object Detection Algorithms:\n\t+ YOLO (You Only Look Once) or SSD (Single Shot Detector) for real-time object detection', '**Topic 6: Navigation System**', '* LIDAR or Sensor Suite:\n\t+ High-resolution LIDAR sensor (e.g., Velodyne HDL-32E)\n\t+ Camera-based navigation system with image processing software\n* Mapping and Localization:\n\t+ SLAM (Simultaneous Localization and Mapping) algorithm for mapping and localization\n\t+ GPS and IMU sensors for additional data fusion', '**Topic 7: Tactile Sensors**', '* Sensor Type:\n\t+ Force-sensitive resistors (FSR) or capacitive touch sensors\n\t+ Tactile force transducers for precise measurement\n* Placement:\n\t+ Place tactile sensors in joints, hands, and feet to monitor contact forces\n* Signal Processing:\n\t+ Analog-to-digital converter (ADC) for signal processing\n\t+ Machine learning frameworks (e.g., TensorFlow, PyTorch) for custom models', '**Topic 8: Power and Cooling**', '* Power Supply:\n\t+ High-capacity battery or power conditioning unit (PCU)\n\t+ Efficient power supply design for reliable operation\n* Cooling System:\n\t+ Heat sinks for electronics cooling\n\t+ Fans or air cooling systems for temperature regulation', 'This list provides a comprehensive overview of the components and topics required to build a humanoid robot with autonomous control, speech recognition, vision system, navigation, and tactile sensors. Please note that this is not an exhaustive list, and additional components may be necessary depending on your specific requirements and design choices.']
    reqdat = requests.get("http://192.168.50.247:9060/total_selected").json()
    #print(reqdat)
    extract_internal = reqdat[email][project_name] 
    #requirement = reqdat[email]['requirement']
    requirement = "I want to built a 6 legs robot with 2 arms to pick up object and it has computer vision and compter on board for autonomouse task processing and navigation system and it can fly and diving under water and it has high capacity battery"
    print(requirement)
    for catego in list(extract_internal):
         #print(catego,extract_internal[catego],str(type(extract_internal[catego])).split("<class ")[1].split(">")[0])
         typeof_data = str(type(extract_internal[catego])).split("<class ")[1].split(">")[0]      
         if typeof_data  == "'list'":
             print("List type components selection")
         if typeof_data == "'str'":
                listnoncat = ['Motion_system','Microcontroller','Single_Board_computer','Navigation_system','Battery']
                if catego not in listnoncat:   
                    print("Component selected: ",catego,extract_internal[catego])
               
                if catego == "Single_Board_computer":
                                   print("Checking the single board computer requirement data processing")   

                if catego == "Motion_system": 
                     print("Checking the driver module and compare with the joint requirement")   
                     #try:
                     requestdocs = requests.get("http://192.168.50.247:7884/doccompmatch_total").json() #Getting the document check 
                     print(requestdocs[email][project_name][catego])
                     listdocs = requestdocs[email][project_name][catego] #Getting the current document 
                     pdfdocs = list(listdocs)  #List of the pdf file 
                     modelfile = list(listdocs.values())

                     try:
                          dataanalytic = {"email":email,"command":"From this  requirement of this robot '"+requirement+"' what this robot structure look like if not include propulsion only manipulators or legs in animal kingdom answer just 1 animal in design term of biomimetic robot with reasonable to task"}
                          llama = requests.post("http://192.168.50.4:7795/components_request",json=dataanalytic).json() 
                          print("Robot structure : ",llama[email])       
                     except:
                           print("Error request AI server")  
                     robot_strucdescp = llama[email]
                     #print(robot_strucdescp)
                     
                     #Classify type of robot from the description of robot 
                     robot_type  = requests.get("http://192.168.50.247:9060/robot_type").json() #Getting the robot type 
                     robot_prop  = requests.get("http://192.168.50.247:9060/robot_prop").json() #Getting the robot property 
                     anatomy_select = requests.post("http://192.168.50.4:8332/llama323db",json={"email":email,"command":"From this robot description "+robot_strucdescp+" what is the robot type from this list "+str(list(robot_type))+" answer in short answer."}).json()
                     anatomyselect =  anatomy_select[email]
                     robotslectanatomy = requests.post("http://192.168.50.4:8466/processing_part_match",json={email:{"project_name":project_name,'command':anatomyselect,'ref_data':list(robot_type)}}).json()
                     print("Selected robot type anatomry: ",robotslectanatomy['max_command'])
                     robottype_structure = robot_type[robotslectanatomy['max_command']] #Get the robot type structure 
                     print("Robot JSON form structure: ",robottype_structure)
                     envjson = json.dumps({"environment": 
                                          {"type": "Aquatic", "depth": [0, 10, 20, 30],
                                            "temperature": [10, 25, 35, 45], 
                                            "salinity": [0, 3.5, 4, 5], "pressure": [0, 100, 200, 300],
                                              "visibility": ["Good", "Fair", "Poor"], 
                                              "obstacles": ["None", "Rocks", "Coral", "Sunken ships"]}, 
                                              "robot_operations": [{"operation_name": "Diving", "duration": [10, 30, 60], "speed": [5, 10, 15]},
                                                                    {"operation_name": "Flying", "duration": [10, 30, 60], "speed": [20, 40, 60]}, 
                                                                    {"operation_name": "Manipulation", "duration": [30, 90, 180], "precision": ["High", "Medium", "Low"]}]})
                     environment_struct = requests.post("http://192.168.50.4:8332/llama323db",json={"email":email,"command":"From this description "+requirement+" what is environment that robot working selected based on requirement analytic of operation in Aerial , Terrain, Aquatic choose based on description. Answer in form of this json format no explaination text just answer in JSON here is example template format "+envjson}).json()
                     print("Extracting the environment_structure",environment_struct[email],type(environment_struct[email]))
                     #Json struct converter
                     #robotdescp_json =  json.loads(environment_struct[email])
                     robotjson_descp = extract_json_from_text(environment_struct[email])[0] #getting the robot json structure 
                     print("Load structure json description: ",robotjson_descp,type(robotjson_descp)) #Getting the JSON form of the structure 
                     listops = {"Aviation":{"Wings":{"Driver_board":"BLDC-motor","Feedback sensor":["Magnetic encoder","FSR senso"]},"Propeller":{"Flight_control":"Flight control with ","Driver_board":"BLDC-motor"}},"Aquatic":{"Driver board":{"Motor":"BLDC Summersible motor"}},"Extraterrestrial":{"Driver_board":{"Propulsion":"Plasma MHD"}},"Terrestrial":{"Servo multiplexer":{"custom_motor":{"Motor":"BLDC-motor","Feedback sensor":"Magnetic encoder"}}}}
                     #Now select the moto based on the environment input and extract the motor type from the json category 
                     jsonoperation = robotjson_descp['robot_operations']  #Getting the robot environment operation
                     #Getting project operation 
                     for ops in jsonoperation:
                          print("Classify robot operation: ",ops["operation_name"])
                          #Use semantic to classify the selected environment 
                          extenv = requests.post("http://192.168.50.4:8466/processing_part_match",json={email:{"project_name":project_name,'command':ops["operation_name"],'ref_data':list(listops)}}).json()
                          print("Environment selected: ",extenv['max_command']) 
                          print("Select actuator or propulsion system",ops['operation_name'],listops[extenv['max_command']])  #Select the actuator or propulsion system  
                          if extenv['max_command'] == "Aviation":
                                      print("Select the propulsion system for the Aviation mode")
                                      print("Selected environment: ",listops[extenv['max_command']])
                                      conv_str = str(list(listops[extenv['max_command']]))
                                      print(conv_str,type(conv_str))
                                      aviation_type = requests.post("http://192.168.50.4:8332/llama323db",json={"email":email,"command":"Select the type of aviation from this list "+conv_str+" and type of robot is "+anatomyselect+" consider weight and power per ratio to choose propulsion answer in short answer"}).json()
                                      print("Selected Propulsion for ",aviation_type[email]) 
                                      #Use semantic to filter data of selection function 
                                      select_propulsion = requests.post("http://192.168.50.4:8466/processing_part_match",json={email:{"project_name":project_name,'command':aviation_type[email],'ref_data':listops[extenv['max_command']]}}).json()
                                      print("Getting propulsion selection: ",select_propulsion) #Getting the propulsion selection 
                                      
                          if extenv['max_command'] == "Aquatic":
                                      print("Select the propulsion system for the Aquatic mode")  

                          if extenv['max_command'] == "Terrestrial":
                                      print("Select the actuator and propulsion on Terrestrial mode")  

                          
Environmental_requirement_design(email,project_name) #Checking the parameter and type of robot 