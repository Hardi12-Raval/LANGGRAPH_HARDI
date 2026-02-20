import streamlit as st
from langgraph_backend import chatbot
from langchain_core.messages import HumanMessage

# with st.chat_message("user"):
#     st.text('hi')

# with st.chat_message("assistant"):
#     st.text('How can I help you?')

# with st.chat_message("user"):
#     st.text('My name is Hardi :)')

#st.session->dict->
CONFIG={"configurable": {"thread_id": "thread-1"}}

if 'message_history' not in st.session_state:
    st.session_state['message_history']=[]


#loading the conversation history
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

user_input=st.chat_input('Type here')

if user_input:

    #first add the message to the message_history
    st.session_state['message_history'].append({'role':'user','content':user_input})

    with st.chat_message("user"):
        st.text(user_input)

    #thread_id = "session_001"

    response = chatbot.invoke(
    {"messages": [HumanMessage(content=user_input)]},
    config=CONFIG
)
 #the user type on our ui that we are sending to our llm and in return llm send some response
    ai_message=response['messages'][-1].content
    #first add the message to the message_history
    st.session_state['message_history'].append({'role':'assistant','content':ai_message})

    with st.chat_message("assistant"):
        st.text(ai_message)

st.title("Hello Streamlit!")
st.write("Your Streamlit app is working 🎉")