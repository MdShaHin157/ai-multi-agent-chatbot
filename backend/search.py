from duckduckgo_search import DDGS

def web_search(query):

    context = ""
    sources = []

    with DDGS() as ddgs:

        results = ddgs.text(query, max_results=5)

        for r in results:

            context += r["body"] + "\n"
            sources.append(r["href"])

    return context, sources