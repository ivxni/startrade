const nodemailer = require('nodemailer');

exports.handler = async (event, context) => {
  // Only allow POST
  if (event.httpMethod !== 'POST') {
    return {
      statusCode: 405,
      body: JSON.stringify({ error: 'Method Not Allowed' })
    };
  }

  // CORS headers
  const headers = {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Access-Control-Allow-Methods': 'POST, OPTIONS'
  };

  // Handle preflight
  if (event.httpMethod === 'OPTIONS') {
    return {
      statusCode: 200,
      headers,
      body: ''
    };
  }

  try {
    const { name, email, company, projectType, budgetRange, timeline, description } = JSON.parse(event.body);

    // Validation
    if (!name || !email || !projectType) {
      return {
        statusCode: 400,
        headers,
        body: JSON.stringify({ error: 'Name, email, and project type are required' })
      };
    }

    // Email validation
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
      return {
        statusCode: 400,
        headers,
        body: JSON.stringify({ error: 'Invalid email address' })
      };
    }

    // Create transporter
    const transporter = nodemailer.createTransport({
      host: process.env.SMTP_HOST,
      port: process.env.SMTP_PORT,
      secure: process.env.SMTP_SECURE === 'true',
      auth: {
        user: process.env.SMTP_USER,
        pass: process.env.SMTP_PASS
      }
    });

    // Email content
    const mailOptions = {
      from: `"${process.env.SITE_NAME} Quote Request" <${process.env.SMTP_USER}>`,
      to: process.env.QUOTE_EMAIL || process.env.CONTACT_EMAIL,
      replyTo: email,
      subject: `New Quote Request: ${projectType}`,
      html: `
        <h2>New Quote Request</h2>
        <h3>Client Information</h3>
        <p><strong>Name:</strong> ${name}</p>
        <p><strong>Email:</strong> ${email}</p>
        ${company ? `<p><strong>Company:</strong> ${company}</p>` : ''}
        
        <h3>Project Details</h3>
        <p><strong>Project Type:</strong> ${projectType}</p>
        ${budgetRange ? `<p><strong>Budget Range:</strong> ${budgetRange}</p>` : ''}
        ${timeline ? `<p><strong>Timeline:</strong> ${timeline}</p>` : ''}
        
        ${description ? `
          <h3>Project Description</h3>
          <p>${description.replace(/\n/g, '<br>')}</p>
        ` : ''}
        
        <hr>
        <p><small>Sent from ${process.env.SITE_URL}</small></p>
      `
    };

    // Send email to company
    await transporter.sendMail(mailOptions);

    // Send confirmation email to client
    const confirmationMail = {
      from: `"${process.env.SITE_NAME}" <${process.env.SMTP_USER}>`,
      to: email,
      subject: `Your Quote Request - ${process.env.SITE_NAME}`,
      html: `
        <h2>Thank you for your quote request!</h2>
        <p>Hi ${name},</p>
        <p>We've received your quote request for <strong>${projectType}</strong> and will review it carefully.</p>
        <p>You can expect a detailed proposal from us within 24 hours covering timeline, milestones, and pricing.</p>
        
        <h3>What happens next?</h3>
        <ul>
          <li>We review your brief and follow up if anything needs clarification</li>
          <li>You receive a detailed proposal covering timeline, milestones, and pricing</li>
          <li>Kickoff begins as soon as we align on scope and responsibilities</li>
        </ul>
        
        <h3>Your Request Summary</h3>
        <p><strong>Project Type:</strong> ${projectType}</p>
        ${budgetRange ? `<p><strong>Budget Range:</strong> ${budgetRange}</p>` : ''}
        ${timeline ? `<p><strong>Timeline:</strong> ${timeline}</p>` : ''}
        
        <hr>
        <p>If you have any immediate questions, feel free to reply to this email or reach us at ${process.env.CONTACT_EMAIL}</p>
        <p>Best regards,<br>The ${process.env.SITE_NAME} Team</p>
        <p><small>${process.env.SITE_URL}</small></p>
      `
    };

    await transporter.sendMail(confirmationMail);

    return {
      statusCode: 200,
      headers,
      body: JSON.stringify({ 
        success: true,
        message: 'Quote request sent successfully! Check your email for confirmation.' 
      })
    };

  } catch (error) {
    console.error('Quote form error:', error);
    return {
      statusCode: 500,
      headers,
      body: JSON.stringify({ 
        error: 'Failed to submit quote request. Please try again later.'
      })
    };
  }
};

