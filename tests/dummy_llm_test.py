"""Pruebas mínimas de LangChain y FAISS sin API keys ni descargas."""

import unittest

from langchain_community.vectorstores import FAISS
from langchain_core.embeddings import FakeEmbeddings
from langchain_core.language_models import FakeListChatModel
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate


class DummyLLMTest(unittest.TestCase):
    def test_cadena_lcel(self):
        llm = FakeListChatModel(responses=["Hola desde el contenedor TAVI"])
        prompt = ChatPromptTemplate.from_messages(
            [("system", "Eres un asistente del curso TAVI."), ("human", "{pregunta}")]
        )
        cadena = prompt | llm | StrOutputParser()

        self.assertEqual(
            cadena.invoke({"pregunta": "¿Funciona la imagen?"}),
            "Hola desde el contenedor TAVI",
        )

    def test_busqueda_faiss(self):
        textos = ["LangChain orquesta LLMs", "FAISS busca vectores", "Docker empaqueta entornos"]
        store = FAISS.from_texts(textos, FakeEmbeddings(size=64))

        self.assertEqual(len(store.similarity_search("vectores", k=2)), 2)


if __name__ == "__main__":
    unittest.main()
