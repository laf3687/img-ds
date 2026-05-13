import os
import sys

path_seperator = os.sep  # DO NOT TOUCH!!!!!

input_folder_name = "input"
output_folder_name = "output"
input_dir_string = input_folder_name + path_seperator
output_dir_string = output_folder_name + path_seperator


def check_folders():
    """
    this checks if the folders exist, and if they dont, make it.
    """
    directory_list = None
    output_list = None
    try:  # check input
        directory_list = os.listdir(input_folder_name)
    except:  # noqa: E722
        print("input Folder not found. Creating new folder")
        os.mkdir(input_folder_name)
        directory_list = os.listdir(input_folder_name)
    try:  # check output
        output_list = os.listdir(output_folder_name)
    except:  # noqa: E722
        print("output Folder not found. Creating new folder")
        os.mkdir(output_folder_name)
        output_list = os.listdir(output_folder_name)

    return directory_list, output_list  # returns input and output folder contents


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
        if iteration != len(dictionary) - 1:
            final_string += split_char + space_char
        iteration += 1
    return final_string


def option_chooser(args):
    """
    Handler for a table of arguments, where user must input a valid choice.
    """
    args_dict = {i: str(args[i]) for i in range(len(args))}
    args_set = {str(args[i]) for i in range(len(args))}
    selected = None
    print("Choose your option:", custom_displayer(args_dict))
    while selected is None:
        user_input = input()
        if user_input in args_set:
            selected = [True, user_input]  # for response
            break
        elif user_input.__contains__("filter:"):
            selected = [False, user_input]
            break
        else:
            print("invalid option")
    return selected


def screen_buffer(boolean):
    if boolean:
        sys.stdout.write("\x1b[?1049h")
    else:
        sys.stdout.write("\x1b[?1049l")
    sys.stdout.flush()


def filtered_options(input_dir, user_input):
    filter_string = user_input.split("filter:").pop()
    proxy = []
    for file in input_dir:
        file = str(file)
        if file.__contains__(filter_string):
            proxy.append(file)
    return proxy


def parse_files(input_dir):
    """
    Choose a file based on the number the file is assigned to.
    """
    directory = list(input_dir)
    while True:
        screen_buffer(True)
        for file_number in range(len(directory)):
            ending = "\n"
            if ((file_number % 2) != 0) and file_number != len(directory) - 1:
                ending = "   "
            print(file_number, ":", directory[file_number], end=ending)
        option = option_chooser(
            [i for i in range(len(directory))]
        )  # calls option chooser to handle this
        if option[0] is False:
            options_filtered = filtered_options(input_dir, option[1])
            if len(options_filtered) > 0:
                directory = list(options_filtered)
                continue
            else:
                continue
        else:
            break
    picked = directory[int(option[1])]
    screen_buffer(False)
    print("Converting file:", picked)
    return picked


def main():
    """
    main function
    """
    input_dir, output_dir = check_folders()
    if len(input_dir) > 0:
        picked = parse_files(input_dir)
        print(picked)
    else:
        print("the directory is empty")


if __name__ == "__main__":
    main()
