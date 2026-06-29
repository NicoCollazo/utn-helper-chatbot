import asyncio
import streamlit as st
from nodes.workflow import get_app
from dotenv import load_dotenv

load_dotenv()

async def main():
    st.set_page_config(page_title="Asesor Académico UTN", page_icon="🎓")

    st.title("🎓 Asesor Académico UTN")
    st.markdown("Preguntame sobre correlativas, materias y recomendaciones de profesores.")

    # Streamlit reruns the script on every interaction. We use st.session_state 
    # to ensure the chat history isn't erased.
    if "messages" not in st.session_state:
        st.session_state.messages = []
        
        st.session_state.messages.append({
            "role": "assistant", 
            "content": "¡Hola! Soy tu asesor virtual. ¿En qué te puedo ayudar hoy con tu plan de estudios?"
        })

    # Render all messages currently stored in the session state
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # This block waits for the user to type something and hit enter
    if prompt := st.chat_input("Escribe tu pregunta aquí... (ej. ¿Qué materias destraba Administración de Recursos?)"):
        
        # Add user message to state and display it
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner('Procesando...'):
                try:
                    inputs = {"query": prompt}
                    config = {"recursion_limit": 10}
                    
                    # Execute the LangGraph workflow
                    events = get_app().astream(inputs, config=config)
                    
                    final_answer = "Lo siento, no pude encontrar una respuesta."
                    
                    # Iterate through the LangGraph output stream to get the final response
                    async for event in events:
                        for v in event.values():
                            if "final_response" in v:
                                final_answer = v["final_response"]
                    
                    # Display the bot's response
                    st.markdown(final_answer)
                    
                    # Save the bot's response to the session state history
                    st.session_state.messages.append({"role": "assistant", "content": final_answer})
                    
                except Exception as e:
                    error_msg = f"Hubo un error de conexión: {e}"
                    st.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})

if __name__ == "__main__":
    asyncio.run(main())