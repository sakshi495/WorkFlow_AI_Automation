import streamlit as st
import pandas as pd
from typing import List, Dict, Any

def _create_dataframe_from_table(data, headers=None):
    """Convert raw table data to a DataFrame."""
    if headers:
        return pd.DataFrame(data, columns=headers)
    return pd.DataFrame(data)

def _ensure_proper_table_format(df: pd.DataFrame) -> pd.DataFrame:
    """Ensure DataFrame has correct formatting and column names."""
    df.columns = [col.strip() for col in df.columns]
    return df.fillna("")

def display_extracted_tables(tables: List[Dict[str, Any]], container=None):
    """
    Display extracted tables in Streamlit with proper formatting.
    
    Args:
        tables: List of table dictionaries with 'data', 'headers', 'type' keys
        container: Streamlit container to display in (optional)
    """
    if not tables:
        if container:
            container.warning("No tables found in the document.")
        else:
            st.warning("No tables found in the document.")
        return
    
    display_container = container if container else st
    
    for i, table in enumerate(tables):
        display_container.subheader(f"📊 Table {i+1}")
        
        df = _create_dataframe_from_table(
            table['data'], 
            table.get('headers', None)
        )
        
        if not df.empty:
            df = _ensure_proper_table_format(df)
            display_container.dataframe(
                df, 
                use_container_width=True,
                hide_index=True
            )
            
            with display_container.expander(f"📋 Table {i+1} Details"):
                st.write(f"**Rows:** {len(df)}")
                st.write(f"**Columns:** {list(df.columns)}")
                st.write(f"**Has Header:** {table.get('has_header', False)}")
                st.write(f"**Extraction Method:** {table.get('type', 'unknown')}")
                
                st.write("**Raw Data:**")
                for j, line in enumerate(table.get('raw_lines', [])):
                    st.code(line)
        else:
            display_container.error(f"Failed to parse table {i+1}")


def _create_dataframe_from_table(table_data, headers=None):
    if not table_data:
        return pd.DataFrame()
    if headers:
        return pd.DataFrame(table_data, columns=headers)
    return pd.DataFrame(table_data)

def _ensure_proper_table_format(df: pd.DataFrame) -> pd.DataFrame:
    df.columns = [str(c).strip() for c in df.columns]
    return df.fillna("")

# def display_extracted_tables(tables: List[Dict[str, Any]], container=None):
#     if not tables:
#         (container or st).warning("No tables found in the document.")
#         return
#     display_container = container or st
#     for i, table in enumerate(tables):
#         display_container.subheader(f"📊 Table {i+1}")
#         df = _create_dataframe_from_table(table.get('data', []), table.get('headers', None))
#         if not df.empty:
#             df = _ensure_proper_table_format(df)
#             display_container.dataframe(df, use_container_width=True, hide_index=True)
#             with display_container.expander(f"📋 Table {i+1} Details"):
#                 display_container.write(f"**Rows:** {len(df)}")
#                 display_container.write(f"**Columns:** {list(df.columns)}")
#                 display_container.write(f"**Has Header:** {table.get('has_header', False)}")
#                 display_container.write(f"**Extraction Method:** {table.get('type', 'unknown')}")
#                 display_container.write("**Raw Data:**")
#                 for line in table.get('raw_lines', []):
#                     display_container.code(line)
#         else:
#             display_container.error(f"Failed to parse table {i+1}")
