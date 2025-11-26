def get_message(stage, user_input=None):
    """Returns next AI message based on the stage of conversation"""
    if stage == 0:
        return "Hello! I am calling to collect some job-related information. Are you available?"
    elif stage == 1:
        return "Do you have any current job openings?"
    elif stage == 2:
        return "What skills are required for these positions?"
    elif stage == 3:
        return "Can you describe the hiring process?"
    elif stage == 4:
        return "Are there any internship or training opportunities available?"
    elif stage == 5:
        return "Could you tell me about the company's work culture?"
    else:
        return "Thank you for your time. Goodbye!"
