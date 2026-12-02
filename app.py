import asyncio

import streamlit as st

from main import graph


st.set_page_config(page_title="News Insights",layout="wide")

st.title("News Search + AI Insights")


query = st.text_input("What topic do you want to search?", "latest AI news")


if st.button("Search and Analyze"):

    with st.spinner(
        "Searching Tavily and analyzing articles..."):

        result = asyncio.run(graph.ainvoke({"query": query}))


    if result.get("error"):

        st.error(result["error"])

    else:

        st.success("Analysis complete!")

        for insight in result["insights"]:

            with st.expander(
                insight["title"],
                expanded=True
            ):

                st.write(
                    insight["summary"]
                )

                st.write(
                    f"**Category:** "
                    f"{insight['category']}"
                )

                st.write(
                    f"**Urgency:** "
                    f"{insight['urgency_score']}/10"
                )

                st.write(
                    "**Topics:** "
                    + ", ".join(insight["topics"])
                )