import streamlit as st
import pandas as pd
import plotly.express as px
import json
import os
 
st.set_page_config(page_title="Expense App",page_icon='💸',layout='wide')
if 'categories'  not in st.session_state:
    st.session_state.categories={
        'uncategorized':[]
    }
if os.path.exists('categories.json'):
    with open('categories.json','r') as f:
        st.session_state.categories=json.load(f)

def save_categories():
    with open('categories.json','w') as f:
        json.dump(st.session_state.categories,f)


def load_transactions(file):
    try:
        df = pd.read_csv(file)

        
        #  CLEAN COLUMN NAMES
       
        df.columns = [col.strip() for col in df.columns]

        
        # AUTO-DETECT COLUMNS
        
        def find_col(possible_names):
            for col in df.columns:
                if any(name in col.lower() for name in possible_names):
                    return col
            return None

        amount_col = find_col(['amount', 'amt', 'value'])
        date_col = find_col(['date', 'time'])
        type_col = find_col(['debit', 'credit', 'type'])
        details_col = find_col(['details', 'description', 'narration', 'remark'])

        if not amount_col or not date_col:
            st.error("CSV must contain Amount and Date columns")
            return None

        
        #  UNIVERSAL AMOUNT CLEAN
        
        df[amount_col] = pd.to_numeric(
            df[amount_col]
            .astype(str)
            .str.replace(",", "", regex=False)
            .str.replace("₹", "", regex=False)
            .str.replace("INR", "", regex=False)
            .str.strip(),
            errors='coerce'
        )

       
        #  UNIVERSAL DATE CLEAN
       
        df[date_col] = pd.to_datetime(
            df[date_col],
            format='mixed',
            dayfirst=True,
            errors='coerce'
        )

        
        #  HANDLE DEBIT/CREDIT
        
        if type_col:
            df[type_col] = df[type_col].astype(str).str.strip()
        else:
            # If no debit/credit column → infer from amount
            df['Debit/Credit'] = df[amount_col].apply(
                lambda x: 'Debit' if x < 0 else 'Credit'
            )
            type_col = 'Debit/Credit'

        #  HANDLE DETAILS COLUMN
       
        if not details_col:
            df['Details'] = 'No Details'
            details_col = 'Details'

        
        #  DROP BAD ROWS
        
        df = df.dropna(subset=[amount_col, date_col])

        
        #  STANDARDIZE COLUMNS
        
        df = df.rename(columns={
            amount_col: 'Amount',
            date_col: 'Date',
            type_col: 'Debit/Credit',
            details_col: 'Details'
        })

        return categorize_transactions(df)

    except Exception as e:
        st.error(f"Error processing the file: {e}")
        return None

def categorize_transactions(df):
    df['Category']='Uncategorized'
    for category,keywords in st.session_state.categories.items():
       if category == 'Uncategorized' or not keywords:
           continue
       
       lowered_keywords=[kw.lower().strip() for kw in keywords]

       for idx,row in df.iterrows():
           details=row['Details'].lower()
           if any(kw in details for kw in lowered_keywords):
               df.at[idx,'Category']=category
    return df

def add_keyword_to_category(category,keyword):
    keyword=keyword.strip()
    if keyword and keyword not in st.session_state.categories[category]:
        st.session_state.categories[category].append(keyword)
        save_categories()
        return True
    return False

def main():
    st.title("Expense App")
    st.subheader("Track your expenses and visualize them with ease!")
    
    uploaded_file=st.file_uploader("Upload your expense CSV file",type=['csv'])
    
    if(uploaded_file is not None):
        df= load_transactions(uploaded_file)

        if df is not None:
            debits_df=df[df["Debit/Credit"]=="Debit"].copy()
            credits_df=df[df["Debit/Credit"]=='Credit'].copy()
            st.session_state.debits_df= debits_df.copy()

            tab1,tab2=st.tabs(["Expenses(Debit)","Expenses(Credit)"])
            with tab1:
              new_categories=st.text_input('New category name')
              add_button=st.button('Add category')
              if add_button and new_categories:
                  if new_categories not in st.session_state.categories:
                      st.session_state.categories[new_categories]=[]
                      save_categories()
                      
                      st.rerun()
              st.subheader('Your Expenses')
              edited_df=st.data_editor(st.session_state.debits_df[['Date','Details','Amount','Category']],
                                       column_config={'Date':st.column_config.DateColumn('Date',format='DD/MM/YYYY'),
                                                      'Amount':st.column_config.NumberColumn('Amount',format='%.2f '),
                                                      'Category':st.column_config.SelectboxColumn('Category',options=list(st.session_state.categories.keys()))},
                                                      hide_index=True,
                                                      use_container_width=True,
                                                      key='category_editor'
                                                        ) 
              save_button=st.button('Apply Changes',type='primary')
              if save_button:
                  for idx,row in edited_df.iterrows():
                      new_category=row['Category']
                      if new_category == st.session_state.debits_df.at[idx,'Category']:
                          continue
                      details=row['Details']
                      st.session_state.debits_df.at[idx,'Category']=new_category
                      add_keyword_to_category(new_category,details)
              st.subheader('Expense Summary')
              category_totals=st.session_state.debits_df.groupby('Category')['Amount'].sum().reset_index()
              category_totals=category_totals.sort_values(by='Amount',ascending=False)
              st.dataframe(
                  category_totals,
                  column_config={'Amount':st.column_config.NumberColumn('Amount',format='%.2f ')},
                  use_container_width=True,
                  hide_index=True)
              fig=px.pie(
                  category_totals,
                  names='Category',
                  values='Amount',
                  title='Expense Distributioni by category'
              )
              st.plotly_chart(fig,use_container_width=True)

                      
            with tab2:
              st.subheader('Payments Summary')
              total_payments=credits_df['Amount'].sum()
              st.metric('Total Payments',f"{total_payments:,.2f} ")
              st.write(credits_df)

main()