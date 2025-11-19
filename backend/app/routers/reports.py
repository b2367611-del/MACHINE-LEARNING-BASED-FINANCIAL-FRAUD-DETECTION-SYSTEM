from fastapi import APIRouter, HTTPException, Response
from datetime import datetime, timedelta
import io
import base64
from typing import Optional

from ..database import get_database

router = APIRouter()

@router.get("/fraud-summary-pdf")
async def generate_fraud_summary_pdf(days: int = 30):
    """Generate PDF report of fraud summary"""
    try:
        from reportlab.lib.pagesizes import letter, A4
        from reportlab.lib import colors
        from reportlab.lib.units import inch
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        
        db = get_database()
        
        # Get data for the report
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        # Summary statistics
        total_transactions = await db.transactions.count_documents({
            "timestamp": {"$gte": start_date, "$lte": end_date}
        })
        fraud_transactions = await db.transactions.count_documents({
            "timestamp": {"$gte": start_date, "$lte": end_date},
            "is_fraud": True
        })
        
        fraud_rate = (fraud_transactions / total_transactions * 100) if total_transactions > 0 else 0
        
        # Create PDF
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            textColor=colors.darkblue
        )
        story.append(Paragraph("Banking Fraud Detection Report", title_style))
        story.append(Spacer(1, 12))
        
        # Report period
        story.append(Paragraph(f"Report Period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}", styles['Normal']))
        story.append(Paragraph(f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}", styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Summary statistics
        story.append(Paragraph("Summary Statistics", styles['Heading2']))
        
        summary_data = [
            ["Metric", "Value"],
            ["Total Transactions", f"{total_transactions:,}"],
            ["Fraud Transactions", f"{fraud_transactions:,}"],
            ["Fraud Rate", f"{fraud_rate:.2f}%"],
        ]
        
        summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(summary_table)
        story.append(Spacer(1, 20))
        
        # Top fraud alerts
        story.append(Paragraph("Recent High-Risk Alerts", styles['Heading2']))
        
        # Get recent high-severity alerts
        alerts = await db.fraud_alerts.find({
            "created_at": {"$gte": start_date, "$lte": end_date},
            "severity": {"$in": ["high", "critical"]}
        }).sort("created_at", -1).limit(10).to_list(length=10)
        
        if alerts:
            alert_data = [["Alert ID", "User ID", "Severity", "Fraud Score", "Status"]]
            
            for alert in alerts[:10]:  # Limit to top 10
                alert_data.append([
                    str(alert["_id"])[:8] + "...",
                    alert["user_id"][:12] + "..." if len(alert["user_id"]) > 12 else alert["user_id"],
                    alert["severity"].upper(),
                    f"{alert['fraud_score']:.3f}",
                    alert["status"].upper()
                ])
            
            alert_table = Table(alert_data, colWidths=[1.5*inch, 1.5*inch, 1*inch, 1*inch, 1*inch])
            alert_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 8)
            ]))
            
            story.append(alert_table)
        else:
            story.append(Paragraph("No high-risk alerts in the selected period.", styles['Normal']))
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        
        return Response(
            content=buffer.getvalue(),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=fraud_report_{datetime.utcnow().strftime('%Y%m%d')}.pdf"}
        )
        
    except ImportError:
        # Fallback if reportlab is not available
        raise HTTPException(
            status_code=500, 
            detail="PDF generation not available. Please install reportlab."
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating PDF: {str(e)}")

@router.get("/fraud-summary-excel")
async def generate_fraud_summary_excel(days: int = 30):
    """Generate Excel report of fraud summary"""
    try:
        import pandas as pd
        import xlsxwriter
        
        db = get_database()
        
        # Get data for the report
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        # Get transactions
        transactions = await db.transactions.find({
            "timestamp": {"$gte": start_date, "$lte": end_date}
        }).to_list(length=None)
        
        # Get fraud alerts
        alerts = await db.fraud_alerts.find({
            "created_at": {"$gte": start_date, "$lte": end_date}
        }).to_list(length=None)
        
        # Create Excel file
        buffer = io.BytesIO()
        
        with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
            # Summary sheet
            summary_data = {
                'Metric': ['Total Transactions', 'Fraud Transactions', 'Fraud Rate (%)', 'Total Alerts'],
                'Value': [
                    len(transactions),
                    len([t for t in transactions if t.get('is_fraud', False)]),
                    (len([t for t in transactions if t.get('is_fraud', False)]) / len(transactions) * 100) if transactions else 0,
                    len(alerts)
                ]
            }
            
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
            # Transactions sheet
            if transactions:
                transactions_df = pd.DataFrame([
                    {
                        'Transaction ID': str(t['_id']),
                        'User ID': t.get('user_id', ''),
                        'Amount': t.get('amount', 0),
                        'Merchant ID': t.get('merchant_id', ''),
                        'Merchant Category': t.get('merchant_category', ''),
                        'Location': t.get('location', ''),
                        'Timestamp': t.get('timestamp', ''),
                        'Is Fraud': t.get('is_fraud', False),
                        'Fraud Score': t.get('fraud_score', 0),
                        'Fraud Reasons': ', '.join(t.get('fraud_reasons', []))
                    }
                    for t in transactions
                ])
                transactions_df.to_excel(writer, sheet_name='Transactions', index=False)
            
            # Alerts sheet
            if alerts:
                alerts_df = pd.DataFrame([
                    {
                        'Alert ID': str(a['_id']),
                        'Transaction ID': a.get('transaction_id', ''),
                        'User ID': a.get('user_id', ''),
                        'Alert Type': a.get('alert_type', ''),
                        'Severity': a.get('severity', ''),
                        'Fraud Score': a.get('fraud_score', 0),
                        'Status': a.get('status', ''),
                        'Created At': a.get('created_at', ''),
                        'Resolved At': a.get('resolved_at', ''),
                        'Fraud Reasons': ', '.join(a.get('fraud_reasons', []))
                    }
                    for a in alerts
                ])
                alerts_df.to_excel(writer, sheet_name='Alerts', index=False)
        
        buffer.seek(0)
        
        return Response(
            content=buffer.getvalue(),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename=fraud_report_{datetime.utcnow().strftime('%Y%m%d')}.xlsx"}
        )
        
    except ImportError:
        raise HTTPException(
            status_code=500, 
            detail="Excel generation not available. Please install pandas and xlsxwriter."
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating Excel: {str(e)}")

@router.get("/transaction-details/{transaction_id}")
async def get_transaction_report_data(transaction_id: str):
    """Get detailed transaction data for reporting"""
    db = get_database()
    
    from bson import ObjectId
    
    try:
        transaction = await db.transactions.find_one({"_id": ObjectId(transaction_id)})
        if not transaction:
            raise HTTPException(status_code=404, detail="Transaction not found")
        
        # Get related alerts
        alerts = await db.fraud_alerts.find({"transaction_id": transaction_id}).to_list(length=None)
        
        return {
            "transaction": {
                "id": str(transaction["_id"]),
                "user_id": transaction.get("user_id"),
                "amount": transaction.get("amount"),
                "merchant_id": transaction.get("merchant_id"),
                "merchant_category": transaction.get("merchant_category"),
                "location": transaction.get("location"),
                "timestamp": transaction.get("timestamp"),
                "is_fraud": transaction.get("is_fraud", False),
                "fraud_score": transaction.get("fraud_score", 0),
                "fraud_reasons": transaction.get("fraud_reasons", []),
                "processed_at": transaction.get("processed_at")
            },
            "alerts": [
                {
                    "id": str(alert["_id"]),
                    "alert_type": alert.get("alert_type"),
                    "severity": alert.get("severity"),
                    "status": alert.get("status"),
                    "created_at": alert.get("created_at"),
                    "resolved_at": alert.get("resolved_at"),
                    "fraud_reasons": alert.get("fraud_reasons", [])
                }
                for alert in alerts
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error retrieving transaction details: {str(e)}")
