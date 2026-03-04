import os
import re
import csv
from datetime import datetime
import fitz  # PyMuPDF

# --- HARDCODED HEADERS (same as original) ---
MEASURE_CODES_HEADER = [
    'OLDLABORFUND.DIRECTINVESTMENTS.LEVEL.DIRECT.M.1@BLF', 'OLDLABORFUND.DEPOSITS.LEVEL.DIRECT.M.1@BLF', 'OLDLABORFUND.BILLS.LEVEL.DIRECT.M.1@BLF',
    'OLDLABORFUND.DOMESTICBONDS.LEVEL.DIRECT.M.1@BLF', 'OLDLABORFUND.DOMESTICEQUITIES.LEVEL.DIRECT.M.1@BLF', 'OLDLABORFUND.FOREIGNINVESTMENTS.LEVEL.DIRECT.M.1@BLF',
    'OLDLABORFUND.FOREIGNBONDS.LEVEL.DIRECT.M.1@BLF', 'OLDLABORFUND.FOREIGNEQUITIES.LEVEL.DIRECT.M.1@BLF', 'OLDLABORFUND.FOREIGNALTERNATIVES.LEVEL.DIRECT.M.1@BLF',
    'OLDLABORFUND.INDIRECTINVESTMENTS.LEVEL.INDIRECT.M.1@BLF', 'OLDLABORFUND.DOMESTICEQUITIES.LEVEL.INDIRECT.M.1@BLF', 'OLDLABORFUND.FOREIGNINVESTMENTS.LEVEL.INDIRECT.M.1@BLF',
    'OLDLABORFUND.FOREIGNBONDS.LEVEL.INDIRECT.M.1@BLF', 'OLDLABORFUND.FOREIGNEQUITIES.LEVEL.INDIRECT.M.1@BLF', 'OLDLABORFUND.FOREIGNALTERNATIVES.LEVEL.INDIRECT.M.1@BLF',
    'OLDLABORFUND.TOTAL.LEVEL.NONE.M.1@BLF', 'OLDLABORFUND.TOTAL.RETURN.NONE.M.1@BLF', 'NEWLABORFUND.TOTAL.RETURN.NONE.M.1@BLF',
    'NEWLABORFUND.DIRECTINVESTMENTS.LEVEL.DIRECT.M.1@BLF', 'NEWLABORFUND.DEPOSITS.LEVEL.DIRECT.M.1@BLF', 'NEWLABORFUND.BILLS.LEVEL.DIRECT.M.1@BLF',
    'NEWLABORFUND.DOMESTICBONDS.LEVEL.DIRECT.M.1@BLF', 'NEWLABORFUND.DOMESTICEQUITIES.LEVEL.DIRECT.M.1@BLF', 'NEWLABORFUND.FOREIGNINVESTMENTS.LEVEL.DIRECT.M.1@BLF',
    'NEWLABORFUND.FOREIGNBONDS.LEVEL.DIRECT.M.1@BLF', 'NEWLABORFUND.FOREIGNEQUITIES.LEVEL.DIRECT.M.1@BLF', 'NEWLABORFUND.FOREIGNALTERNATIVES.LEVEL.DIRECT.M.1@BLF',
    'NEWLABORFUND.INDIRECTINVESTMENTS.LEVEL.INDIRECT.M.1@BLF', 'NEWLABORFUND.DOMESTICEQUITIES.LEVEL.INDIRECT.M.1@BLF', 'NEWLABORFUND.FOREIGNINVESTMENTS.LEVEL.INDIRECT.M.1@BLF',
    'NEWLABORFUND.FOREIGNBONDS.LEVEL.INDIRECT.M.1@BLF', 'NEWLABORFUND.FOREIGNEQUITIES.LEVEL.INDIRECT.M.1@BLF', 'NEWLABORFUND.FOREIGNALTERNATIVES.LEVEL.INDIRECT.M.1@BLF',
    'NEWLABORFUND.TOTAL.LEVEL.NONE.M.1@BLF', 'LABORINSURANCEFUND.DIRECTINVESTMENTS.LEVEL.DIRECT.M.1@BLF', 'LABORINSURANCEFUND.DEPOSITS.LEVEL.DIRECT.M.1@BLF',
    'LABORINSURANCEFUND.BILLS.LEVEL.DIRECT.M.1@BLF', 'LABORINSURANCEFUND.DOMESTICBONDS.LEVEL.DIRECT.M.1@BLF', 'LABORINSURANCEFUND.REALESTATE.LEVEL.DIRECT.M.1@BLF',
    'LABORINSURANCEFUND.GOVERNMENTLOANS.LEVEL.DIRECT.M.1@BLF', 'LABORINSURANCEFUND.COLLATERALIZEDLOANS.LEVEL.DIRECT.M.1@BLF', 'LABORINSURANCEFUND.DOMESTICEQUITIES.LEVEL.DIRECT.M.1@BLF',
    'LABORINSURANCEFUND.FOREIGNINVESTMENTS.LEVEL.DIRECT.M.1@BLF', 'LABORINSURANCEFUND.FOREIGNBONDS.LEVEL.DIRECT.M.1@BLF', 'LABORINSURANCEFUND.FOREIGNEQUITIES.LEVEL.DIRECT.M.1@BLF',
    'LABORINSURANCEFUND.FOREIGNALTERNATIVES.LEVEL.DIRECT.M.1@BLF', 'LABORINSURANCEFUND.INDIRECTINVESTMENTS.LEVEL.INDIRECT.M.1@BLF', 'LABORINSURANCEFUND.DOMESTICEQUITIES.LEVEL.INDIRECT.M.1@BLF',
    'LABORINSURANCEFUND.FOREIGNINVESTMENTS.LEVEL.INDIRECT.M.1@BLF', 'LABORINSURANCEFUND.FOREIGNBONDS.LEVEL.INDIRECT.M.1@BLF', 'LABORINSURANCEFUND.FOREIGNEQUITIES.LEVEL.INDIRECT.M.1@BLF',
    'LABORINSURANCEFUND.FOREIGNALTERNATIVES.LEVEL.INDIRECT.M.1@BLF', 'LABORINSURANCEFUND.TOTAL.LEVEL.NONE.M.1@BLF', 'LABORINSURANCEFUND.TOTAL.RETURN.NONE.M.1@BLF',
    'NATIONALPENSIONINSURANCEFUND.DIRECTINVESTMENTS.LEVEL.DIRECT.M.1@BLF', 'NATIONALPENSIONINSURANCEFUND.DEPOSITS.LEVEL.DIRECT.M.1@BLF', 'NATIONALPENSIONINSURANCEFUND.POLICYLOANS.LEVEL.DIRECT.M.1@BLF',
    'NATIONALPENSIONINSURANCEFUND.BILLS.LEVEL.DIRECT.M.1@BLF', 'NATIONALPENSIONINSURANCEFUND.DOMESTICBONDS.LEVEL.DIRECT.M.1@BLF', 'NATIONALPENSIONINSURANCEFUND.DOMESTICEQUITIES.LEVEL.DIRECT.M.1@BLF',
    'NATIONALPENSIONINSURANCEFUND.FOREIGNINVESTMENTS.LEVEL.DIRECT.M.1@BLF', 'NATIONALPENSIONINSURANCEFUND.FOREIGNBONDS.LEVEL.DIRECT.M.1@BLF', 'NATIONALPENSIONINSURANCEFUND.FOREIGNEQUITIES.LEVEL.DIRECT.M.1@BLF',
    'NATIONALPENSIONINSURANCEFUND.FOREIGNALTERNATIVES.LEVEL.DIRECT.M.1@BLF', 'NATIONALPENSIONINSURANCEFUND.INDIRECTINVESTMENTS.LEVEL.INDIRECT.M.1@BLF', 'NATIONALPENSIONINSURANCEFUND.DOMESTICEQUITIES.LEVEL.INDIRECT.M.1@BLF',
    'NATIONALPENSIONINSURANCEFUND.FOREIGNINVESTMENTS.LEVEL.INDIRECT.M.1@BLF', 'NATIONALPENSIONINSURANCEFUND.FOREIGNBONDS.LEVEL.INDIRECT.M.1@BLF', 'NATIONALPENSIONINSURANCEFUND.FOREIGNEQUITIES.LEVEL.INDIRECT.M.1@BLF',
    'NATIONALPENSIONINSURANCEFUND.FOREIGNALTERNATIVES.LEVEL.INDIRECT.M.1@BLF', 'NATIONALPENSIONINSURANCEFUND.TOTAL.LEVEL.NONE.M.1@BLF', 'NATIONALPENSIONINSURANCEFUND.TOTAL.RETURN.NONE.M.1@BLF'
]

DESCRIPTIONS_HEADER = [
    'Old Labor Fund, Direct Investments, Level, Direct', 'Old Labor Fund, Deposits, Level, Direct', 'Old Labor Fund, Bills, Level, Direct',
    'Old Labor Fund, Domestic Bonds, Level, Direct', 'Old Labor Fund, Domestic Equities, Level, Direct', 'Old Labor Fund, Foreign Investments, Level, Direct',
    'Old Labor Fund, Foreign Bonds, Level, Direct', 'Old Labor Fund, Foreign Equities, Level, Direct', 'Old Labor Fund, Foreign Alternatives, Level, Direct',
    'Old Labor Fund, Indirect Investments, Level, Indirect', 'Old Labor Fund, Domestic Equities, Level, Indirect', 'Old Labor Fund, Foreign Investments, Level, Indirect',
    'Old Labor Fund, Foreign Bonds, Level, Indirect', 'Old Labor Fund, Foreign Equities, Level, Indirect', 'Old Labor Fund, Foreign Alternatives, Level, Indirect',
    'Old Labor Fund, Total, Level, None', 'Old Labor Fund, Total, Return, Direct', 'New Labor Fund, Total, Return, Direct',
    'New Labor Fund, Direct Investments, Level, Direct', 'New Labor Fund, Deposits, Level, Direct', 'New Labor Fund, Bills, Level, Direct',
    'New Labor Fund, Domestic Bonds, Level, Direct', 'New Labor Fund, Domestic Equities, Level, Direct', 'New Labor Fund, Foreign Investments, Level, Direct',
    'New Labor Fund, Foreign Bonds, Level, Direct', 'New Labor Fund, Foreign Equities, Level, Indirect', 'New Labor Fund, Foreign Alternatives, Level, Indirect',
    'New Labor Fund, Indirect Investments, Level, Indirect', 'New Labor Fund, Domestic Equities, Level, Indirect', 'New Labor Fund, Foreign Investments, Level, Indirect',
    'New Labor Fund, Foreign Bonds, Level, Indirect', 'New Labor Fund, Foreign Equities, Level, None', 'New Labor Fund, Foreign Alternatives, Level, Direct',
    'New Labor Fund, Total, Level, Direct', 'Labor Insurance Fund, Direct Investments, Level, Direct', 'Labor Insurance Fund, Deposits, Level, Direct',
    'Labor Insurance Fund, Bills, Level, Direct', 'Labor Insurance Fund, Domestic Bonds, Level, Direct', 'Labor Insurance Fund, Real Estate, Level, Direct',
    'Labor Insurance Fund, Government Loans, Level, Direct', 'Labor Insurance Fund, Collateralized Loans, Level, Direct', 'Labor Insurance Fund, Domestic Equities, Level, Direct',
    'Labor Insurance Fund, Foreign Investments, Level, Direct', 'Labor Insurance Fund, Foreign Bonds, Level, Direct', 'Labor Insurance Fund, Foreign Equities, Level, Indirect',
    'Labor Insurance Fund, Foreign Alternatives, Level, Indirect', 'Labor Insurance Fund, Indirect Investments, Level, Indirect', 'Labor Insurance Fund, Domestic Equities, Level, Indirect',
    'Labor Insurance Fund, Foreign Investments, Level, Indirect', 'Labor Insurance Fund, Foreign Bonds, Level, Indirect', 'Labor Insurance Fund, Foreign Equities, Level, None',
    'Labor Insurance Fund, Foreign Alternatives, Level, Direct', 'Labor Insurance Fund, Total, Level, Direct', 'Labor Insurance Fund, Total, Return, Direct',
    'National Pension Insurance Fund, Direct Investments, Level, Direct', 'National Pension Insurance Fund, Deposits, Level, Direct', 'National Pension Insurance Fund, Policy Loans, Level, Direct',
    'National Pension Insurance Fund, Bills, Level, Direct', 'National Pension Insurance Fund, Domestic Bonds, Level, Direct', 'National Pension Insurance Fund, Domestic Equities, Level, Direct',
    'National Pension Insurance Fund, Foreign Investments, Level, Direct', 'National Pension Insurance Fund, Foreign Bonds, Level, Indirect', 'National Pension Insurance Fund, Foreign Equities, Level, Indirect',
    'National Pension Insurance Fund, Foreign Alternatives, Level, Indirect', 'National Pension Insurance Fund, Indirect Investments, Level, Indirect', 'National Pension Insurance Fund, Domestic Equities, Level, Indirect',
    'National Pension Insurance Fund, Foreign Investments, Level, Indirect', 'National Pension Insurance Fund, Foreign Bonds, Level, None', 'National Pension Insurance Fund, ForeignEquities, Level, None',
    'National Pension Insurance Fund, Foreign Alternatives, Level, None', 'National Pension Insurance Fund, Total, Level, None', 'National Pension Insurance Fund, Total, Return, None'
]

# --- IMPROVED UTILITY FUNCTIONS ---

def read_pdf_text(filepath):
    """從 PDF 檔案中讀取所有文字。"""
    try:
        with fitz.open(filepath) as doc:
            text = "".join(page.get_text() for page in doc)
        return text
    except Exception as e:
        print(f"讀取 {filepath} 時發生錯誤: {e}")
        return None

def clean_value(value_str):
    """移除逗號、百分比符號並去除前後空白。"""
    if not isinstance(value_str, str):
        return value_str
    return value_str.replace(",", "").replace("%", "").replace("％", "").strip()

def format_number(value):
    """Format a numeric string with comma thousands separators for CSV output."""
    if value == 'N/A':
        return value
    try:
        return f"{int(value):,}"
    except (ValueError, TypeError):
        try:
            return f"{float(value):,}"
        except (ValueError, TypeError):
            return value

def find_value_multiple_patterns(patterns, text, flags=re.MULTILINE):
    """使用多個正規表示式模式尋找值，返回第一個匹配的結果。"""
    if isinstance(patterns, str):
        patterns = [patterns]
    
    for pattern in patterns:
        try:
            match = re.search(pattern, text, flags)
            if match:
                return clean_value(match.group(1)) if match.group(1) else 'N/A'
        except Exception as e:
            print(f"Pattern matching error with '{pattern}': {e}")
            continue
    return 'N/A'

def find_value(pattern, text, flags=re.MULTILINE):
    """使用正規表示式尋找單一值。"""
    return find_value_multiple_patterns([pattern], text, flags)

def get_report_date(text_content):
    """從 PDF 內文中擷取年份和月份。"""
    # Try multiple date patterns
    date_patterns = [
        r'(\d{2,3})\s*年\s*截至\s*(\d{1,2})\s*月',
        r'(\d{2,3})年(\d{1,2})月',
        r'(\d{2,3})\s*年\s*(\d{1,2})\s*月'
    ]
    
    for pattern in date_patterns:
        match = re.search(pattern, text_content)
        if match:
            roc_year = int(match.group(1))
            month = int(match.group(2))
            gregorian_year = roc_year + 1911
            return f"{gregorian_year}-{month:02d}"
    return None

# --- IMPROVED PARSING FUNCTIONS ---

def parse_labor_pension_fund(text):
    """解析勞工退休基金報告，包含新舊制基金。"""
    data = {}
    
    # **IMPROVED**: Multiple patterns for return rates
    returns_patterns = [
        r"收益率[/／]報酬率\s*([\d.-]+)[%％]\s*([\d.-]+)[%％]",
        r"收益率/報酬率\s*([\d.-]+)％\s*([\d.-]+)％",
        r"收益率/報酬率\s*([\d.-]+)%\s*([\d.-]+)%",
        r"收益率/報酬率.*?(\d+\.\d+)[%％].*?(\d+\.\d+)[%％]"
    ]
    
    for pattern in returns_patterns:
        match = re.search(pattern, text)
        if match:
            data['NEWLABORFUND.TOTAL.RETURN.NONE.M.1@BLF'] = clean_value(match.group(1))
            data['OLDLABORFUND.TOTAL.RETURN.NONE.M.1@BLF'] = clean_value(match.group(2))
            break
    
    asset_section_match = re.search(r"\(二\)\s*資產配置(.*?)(?=\(三\)|三、)", text, re.DOTALL)
    if not asset_section_match:
        print("警告：在勞工退休基金報告中找不到『資產配置』總區段。")
        return data
    asset_section_text = asset_section_match.group(1)
    
    # 將總區段分割為新舊制基金的部分
    split_match = re.search(r"(1\.\s*新制勞工退休基金.*?)(?=2\.\s*舊制勞工退休基金|$)", asset_section_text, re.DOTALL)
    new_fund_text = split_match.group(1) if split_match else ""
    
    split_match = re.search(r"(2\.\s*舊制勞工退休基金.*)", asset_section_text, re.DOTALL)
    old_fund_text = split_match.group(1) if split_match else ""

    # 解析新制基金
    if new_fund_text:
        data.update({
            'NEWLABORFUND.TOTAL.LEVEL.NONE.M.1@BLF': find_value(r"合\s*計\s*([\d,]+)", new_fund_text)
        })
        direct_match = re.search(r"自行運用(.*?)委託經營", new_fund_text, re.DOTALL)
        if direct_match:
            direct_text = direct_match.group(1)
            data.update({
                'NEWLABORFUND.DIRECTINVESTMENTS.LEVEL.DIRECT.M.1@BLF': find_value(r"自行運用\s*([\d,]+)", new_fund_text),
                'NEWLABORFUND.DEPOSITS.LEVEL.DIRECT.M.1@BLF': find_value(r"轉存金融機構\s*([\d,]+)", direct_text),
                'NEWLABORFUND.BILLS.LEVEL.DIRECT.M.1@BLF': find_value(r"短期票券\s*([\d,]+)", direct_text),
                'NEWLABORFUND.DOMESTICBONDS.LEVEL.DIRECT.M.1@BLF': find_value(r"公債、公司債、金融債券及特別股\s*([\d,]+)", direct_text),
            })
            
            # **IMPROVED**: Multiple patterns for domestic equities
            domestic_equity_patterns = [
                r"股票及受益憑證投資\s*（含期貨）\s*([\d,]+)",
                r"股票及受益憑證投資\s*\(含期貨\)\s*([\d,]+)",
                r"股票及受益憑證投資（含期貨）\s*([\d,]+)",
                r"股票及受益憑證投資\(含期貨\)\s*([\d,]+)"
            ]
            data['NEWLABORFUND.DOMESTICEQUITIES.LEVEL.DIRECT.M.1@BLF'] = find_value_multiple_patterns(
                domestic_equity_patterns, direct_text
            )
            
            foreign_direct_match = re.search(r"國外投資(.*)", direct_text, re.DOTALL)
            if foreign_direct_match:
                foreign_direct_text = foreign_direct_match.group(1)
                data.update({
                    'NEWLABORFUND.FOREIGNINVESTMENTS.LEVEL.DIRECT.M.1@BLF': find_value(r"國外投資\s*([\d,]+)", direct_text),
                    'NEWLABORFUND.FOREIGNBONDS.LEVEL.DIRECT.M.1@BLF': find_value(r"固定收益\s*([\d,]+)", foreign_direct_text),
                    'NEWLABORFUND.FOREIGNEQUITIES.LEVEL.DIRECT.M.1@BLF': find_value(r"權益證券\s*([\d,]+)", foreign_direct_text),
                    'NEWLABORFUND.FOREIGNALTERNATIVES.LEVEL.DIRECT.M.1@BLF': find_value(r"另類投資\s*([\d,]+)", foreign_direct_text),
                })

        indirect_match = re.search(r"委託經營(.*?)合\s*計", new_fund_text, re.DOTALL)
        if indirect_match:
            indirect_text = indirect_match.group(1)
            data.update({
                'NEWLABORFUND.INDIRECTINVESTMENTS.LEVEL.INDIRECT.M.1@BLF': find_value(r"委託經營\s*([\d,]+)", new_fund_text),
                'NEWLABORFUND.DOMESTICEQUITIES.LEVEL.INDIRECT.M.1@BLF': find_value(r"國內委託經營\s*([\d,]+)", indirect_text),
            })
            foreign_indirect_match = re.search(r"國外委託經營(.*)", indirect_text, re.DOTALL)
            if foreign_indirect_match:
                foreign_indirect_text = foreign_indirect_match.group(1)
                data.update({
                    'NEWLABORFUND.FOREIGNINVESTMENTS.LEVEL.INDIRECT.M.1@BLF': find_value(r"國外委託經營\s*([\d,]+)", indirect_text),
                    'NEWLABORFUND.FOREIGNBONDS.LEVEL.INDIRECT.M.1@BLF': find_value(r"固定收益\s*([\d,]+)", foreign_indirect_text),
                    'NEWLABORFUND.FOREIGNEQUITIES.LEVEL.INDIRECT.M.1@BLF': find_value(r"權益證券\s*([\d,]+)", foreign_indirect_text),
                    'NEWLABORFUND.FOREIGNALTERNATIVES.LEVEL.INDIRECT.M.1@BLF': find_value(r"另類投資\s*([\d,]+)", foreign_indirect_text),
                })

    # 解析舊制基金
    if old_fund_text:
        data.update({
            'OLDLABORFUND.TOTAL.LEVEL.NONE.M.1@BLF': find_value(r"合\s*計\s*([\d,]+)", old_fund_text)
        })
        direct_match = re.search(r"自行運用(.*?)委託經營", old_fund_text, re.DOTALL)
        if direct_match:
            direct_text = direct_match.group(1)
            data.update({
                'OLDLABORFUND.DIRECTINVESTMENTS.LEVEL.DIRECT.M.1@BLF': find_value(r"自行運用\s*([\d,]+)", old_fund_text),
                'OLDLABORFUND.DEPOSITS.LEVEL.DIRECT.M.1@BLF': find_value(r"轉存金融機構\s*([\d,]+)", direct_text),
                'OLDLABORFUND.BILLS.LEVEL.DIRECT.M.1@BLF': find_value(r"短期票券\s*([\d,]+)", direct_text),
                'OLDLABORFUND.DOMESTICBONDS.LEVEL.DIRECT.M.1@BLF': find_value(r"公債、金融債券、公司債及證券化商品\s*([\d,]+)", direct_text),
            })
            
            # **IMPROVED**: Multiple patterns for domestic equities  
            domestic_equity_patterns = [
                r"股票及受益憑證投資\s*（含期貨）\s*([\d,]+)",
                r"股票及受益憑證投資\s*\(含期貨\)\s*([\d,]+)",
                r"股票及受益憑證投資（含期貨）\s*([\d,]+)",
                r"股票及受益憑證投資\(含期貨\)\s*([\d,]+)"
            ]
            data['OLDLABORFUND.DOMESTICEQUITIES.LEVEL.DIRECT.M.1@BLF'] = find_value_multiple_patterns(
                domestic_equity_patterns, direct_text
            )
            
            foreign_direct_match = re.search(r"國外投資(.*)", direct_text, re.DOTALL)
            if foreign_direct_match:
                foreign_direct_text = foreign_direct_match.group(1)
                data.update({
                    'OLDLABORFUND.FOREIGNINVESTMENTS.LEVEL.DIRECT.M.1@BLF': find_value(r"國外投資\s*([\d,]+)", direct_text),
                    'OLDLABORFUND.FOREIGNBONDS.LEVEL.DIRECT.M.1@BLF': find_value(r"固定收益\s*([\d,]+)", foreign_direct_text),
                    'OLDLABORFUND.FOREIGNEQUITIES.LEVEL.DIRECT.M.1@BLF': find_value(r"權益證券\s*([\d,]+)", foreign_direct_text),
                    'OLDLABORFUND.FOREIGNALTERNATIVES.LEVEL.DIRECT.M.1@BLF': find_value(r"另類投資\s*([\d,]+)", foreign_direct_text),
                })
        indirect_match = re.search(r"委託經營(.*?)合\s*計", old_fund_text, re.DOTALL)
        if indirect_match:
            indirect_text = indirect_match.group(1)
            data.update({
                'OLDLABORFUND.INDIRECTINVESTMENTS.LEVEL.INDIRECT.M.1@BLF': find_value(r"委託經營\s*([\d,]+)", old_fund_text),
                'OLDLABORFUND.DOMESTICEQUITIES.LEVEL.INDIRECT.M.1@BLF': find_value(r"國內委託經營\s*([\d,]+)", indirect_text),
            })
            foreign_indirect_match = re.search(r"國外委託經營(.*)", indirect_text, re.DOTALL)
            if foreign_indirect_match:
                foreign_indirect_text = foreign_indirect_match.group(1)
                data.update({
                    'OLDLABORFUND.FOREIGNINVESTMENTS.LEVEL.INDIRECT.M.1@BLF': find_value(r"國外委託經營\s*([\d,]+)", indirect_text),
                    'OLDLABORFUND.FOREIGNBONDS.LEVEL.INDIRECT.M.1@BLF': find_value(r"固定收益\s*([\d,]+)", foreign_indirect_text),
                    'OLDLABORFUND.FOREIGNEQUITIES.LEVEL.INDIRECT.M.1@BLF': find_value(r"權益證券\s*([\d,]+)", foreign_indirect_text),
                    'OLDLABORFUND.FOREIGNALTERNATIVES.LEVEL.INDIRECT.M.1@BLF': find_value(r"另類投資\s*([\d,]+)", foreign_indirect_text),
                })
    return data

def parse_labor_insurance_fund(text):
    """解析勞工保險基金報告。"""
    data = {}
    
    # **IMPROVED**: Multiple patterns for return rates
    return_patterns = [
        r"勞保基金\s*.*?收益率[/／]報酬率\s*([\d.-]+)[%％]",
        r"收益率[/／]報酬率\s*([\d.-]+)[%％]",
        r"勞工保險基金.*?收益率.*?(\d+\.\d+)[%％]"
    ]
    data['LABORINSURANCEFUND.TOTAL.RETURN.NONE.M.1@BLF'] = find_value_multiple_patterns(
        return_patterns, text, re.DOTALL
    )
    
    asset_match = re.search(r"\(二\)\s*資產配置(.*?)(?=\(三\)|三、)", text, re.DOTALL)
    if not asset_match:
        print("警告：在勞工保險基金報告中找不到資產配置區段。")
        return data
    asset_text = asset_match.group(1)
    data.update({
        'LABORINSURANCEFUND.TOTAL.LEVEL.NONE.M.1@BLF': find_value(r"合\s*計\s*([\d,]+)", asset_text)
    })
    direct_match = re.search(r"自行運用(.*?)委託經營", asset_text, re.DOTALL)
    if direct_match:
        direct_text = direct_match.group(1)
        data.update({
            'LABORINSURANCEFUND.DIRECTINVESTMENTS.LEVEL.DIRECT.M.1@BLF': find_value(r"自行運用\s*([\d,]+)", asset_text),
            'LABORINSURANCEFUND.DEPOSITS.LEVEL.DIRECT.M.1@BLF': find_value(r"轉存金融機構\s*([\d,]+)", direct_text),
            'LABORINSURANCEFUND.BILLS.LEVEL.DIRECT.M.1@BLF': find_value(r"短期票券\s*([\d,]+)", direct_text),
            'LABORINSURANCEFUND.DOMESTICBONDS.LEVEL.DIRECT.M.1@BLF': find_value(r"公債、公司債、金融債券及特別股\s*([\d,]+)", direct_text),
            'LABORINSURANCEFUND.REALESTATE.LEVEL.DIRECT.M.1@BLF': find_value(r"房屋及土地\s*([\d,]+)", direct_text),
            'LABORINSURANCEFUND.GOVERNMENTLOANS.LEVEL.DIRECT.M.1@BLF': find_value(r"政府或公營事業貸款\s*([\d,]+)", direct_text),
            'LABORINSURANCEFUND.COLLATERALIZEDLOANS.LEVEL.DIRECT.M.1@BLF': find_value(r"被保險人貸款\s*([\d,]+)", direct_text),
        })
        
        # **IMPROVED**: Multiple patterns for domestic equities
        domestic_equity_patterns = [
            r"股票及受益憑證投資\s*（含期貨）\s*([\d,]+)",
            r"股票及受益憑證投資\s*\(含期貨\)\s*([\d,]+)",
            r"股票及受益憑證投資（含期貨）\s*([\d,]+)",
            r"股票及受益憑證投資\(含期貨\)\s*([\d,]+)"
        ]
        data['LABORINSURANCEFUND.DOMESTICEQUITIES.LEVEL.DIRECT.M.1@BLF'] = find_value_multiple_patterns(
            domestic_equity_patterns, direct_text
        )
        
        foreign_direct_match = re.search(r"國外投資(.*)", direct_text, re.DOTALL)
        if foreign_direct_match:
            foreign_direct_text = foreign_direct_match.group(1)
            data.update({
                'LABORINSURANCEFUND.FOREIGNINVESTMENTS.LEVEL.DIRECT.M.1@BLF': find_value(r"國外投資\s*([\d,]+)", direct_text),
                'LABORINSURANCEFUND.FOREIGNBONDS.LEVEL.DIRECT.M.1@BLF': find_value(r"固定收益\s*([\d,]+)", foreign_direct_text),
                'LABORINSURANCEFUND.FOREIGNEQUITIES.LEVEL.DIRECT.M.1@BLF': find_value(r"權益證券\s*([\d,]+)", foreign_direct_text),
                'LABORINSURANCEFUND.FOREIGNALTERNATIVES.LEVEL.DIRECT.M.1@BLF': find_value(r"另類投資\s*([\d,]+)", foreign_direct_text),
            })
    indirect_match = re.search(r"委託經營(.*?)合\s*計", asset_text, re.DOTALL)
    if indirect_match:
        indirect_text = indirect_match.group(1)
        data.update({
            'LABORINSURANCEFUND.INDIRECTINVESTMENTS.LEVEL.INDIRECT.M.1@BLF': find_value(r"委託經營\s*([\d,]+)", asset_text),
            'LABORINSURANCEFUND.DOMESTICEQUITIES.LEVEL.INDIRECT.M.1@BLF': find_value(r"國內委託經營\s*([\d,]+)", indirect_text),
        })
        foreign_indirect_match = re.search(r"國外委託經營(.*)", indirect_text, re.DOTALL)
        if foreign_indirect_match:
            foreign_indirect_text = foreign_indirect_match.group(1)
            data.update({
                'LABORINSURANCEFUND.FOREIGNINVESTMENTS.LEVEL.INDIRECT.M.1@BLF': find_value(r"國外委託經營\s*([\d,]+)", indirect_text),
                'LABORINSURANCEFUND.FOREIGNBONDS.LEVEL.INDIRECT.M.1@BLF': find_value(r"固定收益\s*([\d,]+)", foreign_indirect_text),
                'LABORINSURANCEFUND.FOREIGNEQUITIES.LEVEL.INDIRECT.M.1@BLF': find_value(r"權益證券\s*([\d,]+)", foreign_indirect_text),
                'LABORINSURANCEFUND.FOREIGNALTERNATIVES.LEVEL.INDIRECT.M.1@BLF': find_value(r"另類投資\s*([\d,]+)", foreign_indirect_text),
            })
    return data

def parse_national_pension_fund(text):
    """解析國民年金保險基金報告。"""
    data = {}
    
    # **IMPROVED**: Multiple patterns for return rates
    return_patterns = [
        r"國保基金\s*.*?收益率[/／]報酬率\s*([\d.-]+)[%％]",
        r"收益率[/／]報酬率\s*([\d.-]+)[%％]",
        r"國民年金保險基金.*?收益率.*?(\d+\.\d+)[%％]"
    ]
    data['NATIONALPENSIONINSURANCEFUND.TOTAL.RETURN.NONE.M.1@BLF'] = find_value_multiple_patterns(
        return_patterns, text, re.DOTALL
    )
    
    asset_match = re.search(r"\(二\)\s*資產配置(.*?)(?=\(三\)|三、)", text, re.DOTALL)
    if not asset_match:
        print("警告：在國民年金保險基金報告中找不到資產配置區段。")
        return data
    asset_text = asset_match.group(1)
    data.update({
        'NATIONALPENSIONINSURANCEFUND.TOTAL.LEVEL.NONE.M.1@BLF': find_value(r"合\s*計\s*([\d,]+)", asset_text)
    })
    direct_match = re.search(r"自行運用(.*?)委託經營", asset_text, re.DOTALL)
    if direct_match:
        direct_text = direct_match.group(1)
        data.update({
            'NATIONALPENSIONINSURANCEFUND.DIRECTINVESTMENTS.LEVEL.DIRECT.M.1@BLF': find_value(r"自行運用\s*([\d,]+)", asset_text),
            'NATIONALPENSIONINSURANCEFUND.DEPOSITS.LEVEL.DIRECT.M.1@BLF': find_value(r"轉存金融機構\s*([\d,]+)", direct_text),
            'NATIONALPENSIONINSURANCEFUND.BILLS.LEVEL.DIRECT.M.1@BLF': find_value(r"短期票券\s*([\d,]+)", direct_text),
            'NATIONALPENSIONINSURANCEFUND.DOMESTICBONDS.LEVEL.DIRECT.M.1@BLF': find_value(r"公債、公司債、金融債券及特別股\s*([\d,]+)", direct_text),
        })
        
        # **IMPROVED**: Multiple patterns for policy loans
        policy_loan_patterns = [
            r"政策性貸款\s*([\d,]+)",
            r"政策性?\s*貸款\s*([\d,]+)",
            r"政策\s*性?\s*貸款\s*([\d,]+)"
        ]
        data['NATIONALPENSIONINSURANCEFUND.POLICYLOANS.LEVEL.DIRECT.M.1@BLF'] = find_value_multiple_patterns(
            policy_loan_patterns, direct_text
        )
        
        # **IMPROVED**: Multiple patterns for domestic equities
        domestic_equity_patterns = [
            r"股票及受益憑證投資\s*（含期貨）\s*([\d,]+)",
            r"股票及受益憑證投資\s*\(含期貨\)\s*([\d,]+)",
            r"股票及受益憑證投資（含期貨）\s*([\d,]+)",
            r"股票及受益憑證投資\(含期貨\)\s*([\d,]+)"
        ]
        data['NATIONALPENSIONINSURANCEFUND.DOMESTICEQUITIES.LEVEL.DIRECT.M.1@BLF'] = find_value_multiple_patterns(
            domestic_equity_patterns, direct_text
        )
        
        foreign_direct_match = re.search(r"國外投資(.*)", direct_text, re.DOTALL)
        if foreign_direct_match:
            foreign_direct_text = foreign_direct_match.group(1)
            data.update({
                'NATIONALPENSIONINSURANCEFUND.FOREIGNINVESTMENTS.LEVEL.DIRECT.M.1@BLF': find_value(r"國外投資\s*([\d,]+)", direct_text),
                'NATIONALPENSIONINSURANCEFUND.FOREIGNBONDS.LEVEL.DIRECT.M.1@BLF': find_value(r"固定收益\s*([\d,]+)", foreign_direct_text),
                'NATIONALPENSIONINSURANCEFUND.FOREIGNEQUITIES.LEVEL.DIRECT.M.1@BLF': find_value(r"權益證券\s*([\d,]+)", foreign_direct_text),
                'NATIONALPENSIONINSURANCEFUND.FOREIGNALTERNATIVES.LEVEL.DIRECT.M.1@BLF': find_value(r"另類投資\s*([\d,]+)", foreign_direct_text),
            })
    indirect_match = re.search(r"委託經營(.*?)合\s*計", asset_text, re.DOTALL)
    if indirect_match:
        indirect_text = indirect_match.group(1)
        data.update({
            'NATIONALPENSIONINSURANCEFUND.INDIRECTINVESTMENTS.LEVEL.INDIRECT.M.1@BLF': find_value(r"委託經營\s*([\d,]+)", asset_text),
            'NATIONALPENSIONINSURANCEFUND.DOMESTICEQUITIES.LEVEL.INDIRECT.M.1@BLF': find_value(r"國內委託經營\s*([\d,]+)", indirect_text),
        })
        foreign_indirect_match = re.search(r"國外委託經營(.*)", indirect_text, re.DOTALL)
        if foreign_indirect_match:
            foreign_indirect_text = foreign_indirect_match.group(1)
            data.update({
                'NATIONALPENSIONINSURANCEFUND.FOREIGNINVESTMENTS.LEVEL.INDIRECT.M.1@BLF': find_value(r"國外委託經營\s*([\d,]+)", indirect_text),
                'NATIONALPENSIONINSURANCEFUND.FOREIGNBONDS.LEVEL.INDIRECT.M.1@BLF': find_value(r"固定收益\s*([\d,]+)", foreign_indirect_text),
                'NATIONALPENSIONINSURANCEFUND.FOREIGNEQUITIES.LEVEL.INDIRECT.M.1@BLF': find_value(r"權益證券\s*([\d,]+)", foreign_indirect_text),
                'NATIONALPENSIONINSURANCEFUND.FOREIGNALTERNATIVES.LEVEL.INDIRECT.M.1@BLF': find_value(r"另類投資\s*([\d,]+)", foreign_indirect_text),
            })
    return data

# --- MAIN EXECUTION ---

def main():
    """主函式，用於尋找 PDF、解析並寫入輸出的 CSV 檔案。"""
    
    target_directory = input("請輸入要掃描的資料夾路徑（或直接按 Enter 使用目前所在資料夾）：")
    if not target_directory:
        target_directory = os.getcwd()
    
    print(f"\n正在掃描資料夾及其子資料夾中的 PDF 報告：{target_directory}")

    # --- 檔案探索與分組 ---
    monthly_files = {}
    for root, _, files in os.walk(target_directory):
        for filename in files:
            if not filename.lower().endswith(".pdf"):
                continue

            fund_type = None
            if "勞工退休基金" in filename:
                fund_type = "labor_pension"
            elif "勞工保險基金" in filename:
                fund_type = "labor_insurance"
            elif "國民年金保險基金" in filename:
                fund_type = "national_pension"
            
            if not fund_type:
                continue

            filepath = os.path.join(root, filename)
            text = read_pdf_text(filepath)
            if not text:
                continue

            report_date = get_report_date(text)
            if not report_date:
                print(f"警告：無法確定檔案 {filename} 的報告日期。已跳過。")
                continue

            if report_date not in monthly_files:
                monthly_files[report_date] = {}
            monthly_files[report_date][fund_type] = {'path': filepath, 'text': text, 'filename': filename}

    if not monthly_files:
        print("在指定的資料夾中找不到有效的 PDF 報告。")
        return

    # --- 處理與 CSV 生成 ---
    output_filename = f"IMPROVED_MAPPED_DATA_TFMD_DATA_{datetime.now().strftime('%Y%m%d')}.csv"
    
    with open(output_filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([''] + MEASURE_CODES_HEADER)
        writer.writerow([''] + DESCRIPTIONS_HEADER)

        for report_date in sorted(monthly_files.keys()):
            print(f"\n正在處理 {report_date} 的資料...")
            
            file_group = monthly_files[report_date]
            
            if len(file_group) < 3:
                print(f"警告：{report_date} 的資料不完整。只找到 {len(file_group)} 份報告（共 3 份）。已跳過。")
                continue

            all_data = {}
            
            print(f"  - 正在解析：{file_group['labor_pension']['filename']}")
            all_data.update(parse_labor_pension_fund(file_group['labor_pension']['text']))
            
            print(f"  - 正在解析：{file_group['labor_insurance']['filename']}")
            all_data.update(parse_labor_insurance_fund(file_group['labor_insurance']['text']))
            
            print(f"  - 正在解析：{file_group['national_pension']['filename']}")
            all_data.update(parse_national_pension_fund(file_group['national_pension']['text']))

            final_row = [report_date] + [format_number(all_data.get(code, 'N/A')) for code in MEASURE_CODES_HEADER]
            writer.writerow(final_row)
            
            # **NEW**: Report extraction statistics
            extracted_count = sum(1 for code in MEASURE_CODES_HEADER if all_data.get(code, 'N/A') != 'N/A')
            success_rate = (extracted_count / len(MEASURE_CODES_HEADER)) * 100
            print(f"已成功映射 {report_date} 的資料。成功率: {success_rate:.1f}% ({extracted_count}/{len(MEASURE_CODES_HEADER)})")

    print(f"\n處理完成。輸出檔案已建立：{output_filename}")

if __name__ == "__main__":
    main()