import streamlit as st
from backend_tool import chatbot, retrive_all_threads
from langchain_core.messages import HumanMessage
import uuid 


def genrate_thread_id():
     thread_id = uuid.uuid4()
     return str(thread_id)


def reset_chat():
    thread_id = genrate_thread_id()
    st.session_state['thread_id'] = thread_id
    add_thread(thread_id)
    st.session_state['message_history'] = []
    st.rerun()

def add_thread(thread_id):
     if thread_id not in st.session_state['chat_threads']:
          st.session_state['chat_threads'].append(thread_id)

def load_conversation(thread_id):
    state = chatbot.get_state(
        config={"configurable": {"thread_id": thread_id}}
    )
    return state.values.get("messages", [])
     





#*********************** Session Setupu*******************
# Session Setup
if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = retrive_all_threads()

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = genrate_thread_id()

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = load_conversation(
        st.session_state['thread_id']
    )

add_thread(st.session_state['thread_id'])




#______________________________sidebar------------------
st.sidebar.title('LangGraph Chatbot')

if st.sidebar.button('New Chat'):
     reset_chat()

st.sidebar.header('My Conversations')

for thread_id in st.session_state['chat_threads'][::-1]:

    if st.sidebar.button(thread_id,key=f'thread_{thread_id}'):
        st.session_state['thread_id'] = thread_id
        messages = load_conversation(thread_id)

        temp_messages = []

        for msg in messages:
            if isinstance(msg,HumanMessage):
                role = 'user'
            else:
                role = 'ai'
            temp_messages.append({'role':role,'content':msg.content})
        st.session_state['message_history'] = temp_messages
        st.rerun()








for message in st.session_state['message_history']:
     with st.chat_message(message['role']):
        st.text(message['content'])



user_input = st.chat_input('Type here')

if user_input:
    st.session_state['message_history'].append({'role':'user','content':user_input})
    with st.chat_message('user'):
        st.text(user_input)
    CONFIG = {
        'configurable':{'thread_id':st.session_state['thread_id']}}

    
    with st.chat_message('ai'):
            ai_message = st.write_stream(
                 message_Chunck.content for message_Chunck,metadata in chatbot.stream(
                      {'messages':[HumanMessage(content=user_input)]},
                          config = CONFIG,
                          stream_mode='messages'
                 )
            )
    st.session_state['message_history'].append({'role':'ai','content':ai_message})
