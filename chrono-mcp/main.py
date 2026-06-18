from fastmcp import FastMCP
from app.core.config import settings
from app.services.chrono_service import ChronoService

# Initialisierung des Chrono-MCP
mcp = FastMCP("CHRONO-MCP")

@mcp.tool(
    name="parse_date_expression",
    description=(
        "Übersetzt JEDE deutsche zeitliche Angabe des Nutzers in exakte MSSQL-Zeitstempel. "
        "Beispiele: 'gestern', 'letzte 3 Tage', 'letzte Woche', 'vom 12.03. bis 15.03.', 'vorletzter Dienstag'."
    )
)
def parse_date_expression(text: str) -> dict:
    return ChronoService.resolve_natural_language(text)


if __name__ == "__main__":
    print(f"Starte CHRONO-MCP mit NLP-Engine auf {settings.MCP_HOST}:{settings.MCP_PORT}...")
    mcp.run(transport="sse", host=settings.MCP_HOST, port=settings.MCP_PORT)
