"""
This script takes images and creates proxy versions of them, outputting them to an output folder.
"""
import os
import subprocess
# import time 
import re

RESOLUTION_FACTORS = [2,4] # this is the dividing factors the proxy will output (1000 pixels by 2 will be 500 pixels)

path_seperator = os.sep # DO NOT TOUCH!!!!!

input_folder_name = "input"
output_folder_name = "output"
input_dir_string = input_folder_name+path_seperator
output_dir_string = output_folder_name+path_seperator


def check_folders():
    """
    this checks if the folders exist, and if they dont, make it.
    """
    directory_list = None
    output_list = None
    try: # check input
        directory_list = os.listdir(input_folder_name)
    except:  # noqa: E722
        print("input Folder not found. Creating new folder")
        os.mkdir(input_folder_name)
        directory_list = os.listdir(input_folder_name)
    try: # check output
        output_list = os.listdir(output_folder_name)
    except:  # noqa: E722
        print("output Folder not found. Creating new folder")
        os.mkdir(output_folder_name)
        output_list = os.listdir(output_folder_name)

    return directory_list,output_list # returns input and output folder contents

def custom_displayer(dictionary):
    """
    custom displayer for a dictionary
    """
    split_char = ","
    space_char = " "
    final_string = ""
    iteration = 0
    for index in dictionary:
        value = dictionary[index]
        final_string += value 
        if iteration != len(dictionary)-1:
            final_string += split_char + space_char
        iteration += 1
    return final_string

def option_chooser(args):
    """
    Handler for a table of arguments, where user must input a valid choice.
    """
    args_dict = {i : str(args[i]) for i in range(len(args))}
    args_set = {str(args[i]) for i in range(len(args))}
    selected = None
    print("Choose your option:",custom_displayer(args_dict))
    while selected is None:
        user_input = input()
        if user_input in args_set:
            selected = user_input
            break
        else:
            print("invalid option")
    return selected

def parse_files(input_dir):
    """
    Choose a file based on the number the file is assigned to.
    """
    print("Pick the file based on number")
    for file_number in range(len(input_dir)):
        print(file_number,":",input_dir[file_number])
    option = option_chooser(
        [i for i in range(len(input_dir))]
    ) # calls option chooser to handle this
    picked = input_dir[int(option)]
    print("Converting file:",picked)
    return picked
        
def call_with_output(command):
    """
    https://stackoverflow.com/questions/7575284/check-output-from-calledprocesserror/8235171#8235171
    this is to call a command which is used to silently handle commands.
    """
    success = False
    try:
        output = subprocess.check_output(command, stderr=subprocess.STDOUT).decode()
        success = True 
    except subprocess.CalledProcessError as e:
        output = e.output.decode()
    except Exception as e:
        # check_call can raise other exceptions, such as FileNotFoundError
        output = str(e)
    return(success, output)

def get_resolution(input_file):
    """
    gets resolution of a JPG file.
    """
    ffprobe = call_with_output([
        "ffprobe",
        "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=width,height",
        "-of", "csv=s=x:p=0",
        input_dir_string+input_file,
    ])
    if ffprobe[0] is True:
        reformat = re.search(r"\d+x\d+",ffprobe[1]).group(0) # REGEX to get resolution of file
        resolution = [int(i) for i in reformat.split("x")]
        return resolution
    else:
        print("SOMETHING WENT TERRIBLY WRONG!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
     
def generate_proxy_resolutions(resolution):
    """
    create list of proxy resolutions for each file.
    """
    proxy = []
    for divisor in RESOLUTION_FACTORS:
        proxy_width = resolution[0] // divisor
        proxy_height = resolution[1] // divisor
        proxy.append([proxy_width,proxy_height])
    return proxy

def convert(file_name,resolutions):
    """
    handler to convert the files based on the resolutions
    """
    indicies = 0
    truths = []
    for proxy_resolution in resolutions:
        width = proxy_resolution[0]
        height = proxy_resolution[1]
        ffmpeg = call_with_output([
            "ffmpeg",
            "-y", # overrides the Y/N selection. Will override files.
            "-i", input_dir_string+file_name,
            "-vf","scale="+str(width)+":"+str(height),
            output_dir_string+file_name+"_ds_"+str(RESOLUTION_FACTORS[indicies])+"x.jpg"

        ])
        if ffmpeg[0]:
            truths.append(True)
        else:
            truths.append(False)
        indicies += 1
    if False not in truths:
        print("Successfully generated proxy resolution factors of",str(RESOLUTION_FACTORS),"on file",file_name)
    else:
        print("Something went wrong when converting",file_name)
    

def main():
    """
    main function
    """
    input_dir,output_dir = check_folders()
    if len(input_dir) > 0:
        option = option_chooser(("single","batch"))
        if option == "single":
            picked = parse_files(input_dir)
            resolution = get_resolution(picked)
            resolutions = generate_proxy_resolutions(resolution)
            convert(picked,resolutions)
        elif option == "batch":
            print("batch converting "+str(len(input_dir))+" file(s) in input folder")
            for file_name in input_dir:
                print("converting: " + file_name)
                resolution = get_resolution(file_name)
                
                resolutions = generate_proxy_resolutions(resolution)
                convert(file_name,resolutions)
    else:
        print("the directory is empty")




if __name__ == "__main__":
    main()