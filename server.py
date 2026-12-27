from mcp.server.mcpserver import MCPServer
from tools import check_rdtr_quality

mcp = MCPServer("spatial-qa-mcp")


@mcp.tool()
def audit_rdtr_layer(
    file_path: str,
    target_epsg: int = 32748,
    required_columns: str = "id_zona,kode_zona,zona,sub_zona,kdb_max,klb_max",
) -> dict:
    """
    Audit kualitas data spasial RTRW/RDTR (CRS, validitas geometri, overlap,
    total luas dalam hektare, dan kelengkapan atribut wajib).
    """
    cols = [c.strip() for c in required_columns.split(",") if c.strip()]
    return check_rdtr_quality(
        file_path=file_path,
        target_epsg=target_epsg,
        required_cols=cols,
    )


if __name__ == "__main__":
    mcp.run()
