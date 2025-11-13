import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import {
  faUser,
  faEnvelope,
  faLock,
  faTrash,
  faSave,
  faKey
} from "@fortawesome/free-solid-svg-icons";
import styles from "./DashboardSettings.module.scss";
import DashboardSidebar from "../../components/DashboardSidebar/DashboardSidebar";
import CleanBackground from "../../components/CleanBackground/CleanBackground";
import SEO from "../../components/seo/SEO";

const DashboardSettings = () => {
  const navigate = useNavigate();
  const [user, setUser] = useState(null);
  const [licenseStatus, setLicenseStatus] = useState(null);
  const [formData, setFormData] = useState({
    name: '',
    email: ''
  });
  const [passwordData, setPasswordData] = useState({
    currentPassword: '',
    newPassword: '',
    confirmPassword: ''
  });
  const [isSaving, setIsSaving] = useState(false);
  const [isChangingPassword, setIsChangingPassword] = useState(false);
  const [message, setMessage] = useState({ type: '', text: '' });
  const [passwordMessage, setPasswordMessage] = useState({ type: '', text: '' });
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const [emailChanged, setEmailChanged] = useState(false);

  useEffect(() => {
    const token = localStorage.getItem('auth_token');
    const userStr = localStorage.getItem('user');
    
    if (!token || !userStr) {
      navigate('/login');
      return;
    }

    try {
      const userData = JSON.parse(userStr);
      setUser(userData);
      setFormData({
        name: userData.name || userData.username || '',
        email: userData.email || ''
      });

      // Fetch license status
      fetch('http://localhost:8000/api/license/status', {
        headers: { 'Authorization': `Bearer ${token}` }
      })
        .then(res => res.json())
        .then(data => setLicenseStatus(data))
        .catch(err => console.error('Failed to load license status:', err));
    } catch (e) {
      console.error('Failed to parse user data');
    }
  }, [navigate]);

  const handleSave = async () => {
    setIsSaving(true);
    setMessage({ type: '', text: '' });
    setEmailChanged(false);

    const originalEmail = user?.email;
    const newEmail = formData.email;

    try {
      const token = localStorage.getItem('auth_token');
      const response = await fetch('http://localhost:8000/api/user/profile', {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(formData)
      });

      if (response.ok) {
        const updatedUser = await response.json();
        localStorage.setItem('user', JSON.stringify(updatedUser));
        setUser(updatedUser);
        
        if (originalEmail !== newEmail) {
          setEmailChanged(true);
          setMessage({ 
            type: 'success', 
            text: 'Profile updated! Please check your new email for verification.' 
          });
        } else {
          setMessage({ type: 'success', text: 'Profile updated successfully!' });
        }
      } else {
        setMessage({ type: 'error', text: 'Failed to update profile' });
      }
    } catch (error) {
      setMessage({ type: 'error', text: 'An error occurred. Please try again.' });
    } finally {
      setIsSaving(false);
    }
  };

  const handleChangePassword = async () => {
    setPasswordMessage({ type: '', text: '' });

    if (passwordData.newPassword !== passwordData.confirmPassword) {
      setPasswordMessage({ type: 'error', text: 'Passwords do not match' });
      return;
    }

    if (passwordData.newPassword.length < 8) {
      setPasswordMessage({ type: 'error', text: 'Password must be at least 8 characters' });
      return;
    }

    setIsChangingPassword(true);

    try {
      const token = localStorage.getItem('auth_token');
      const response = await fetch('http://localhost:8000/api/user/change-password', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          current_password: passwordData.currentPassword,
          new_password: passwordData.newPassword
        })
      });

      if (response.ok) {
        setPasswordMessage({ type: 'success', text: 'Password changed successfully!' });
        setPasswordData({
          currentPassword: '',
          newPassword: '',
          confirmPassword: ''
        });
      } else {
        const data = await response.json();
        setPasswordMessage({ type: 'error', text: data.detail || 'Failed to change password' });
      }
    } catch (error) {
      setPasswordMessage({ type: 'error', text: 'An error occurred. Please try again.' });
    } finally {
      setIsChangingPassword(false);
    }
  };

  const handleDeleteAccount = async () => {
    try {
      const token = localStorage.getItem('auth_token');
      const response = await fetch('http://localhost:8000/api/user/delete', {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });

      if (response.ok) {
        localStorage.removeItem('auth_token');
        localStorage.removeItem('user');
        navigate('/');
      } else {
        setMessage({ type: 'error', text: 'Failed to delete account' });
      }
    } catch (error) {
      setMessage({ type: 'error', text: 'An error occurred. Please try again.' });
    }
  };

  return (
    <div className={styles.dashboard}>
      <CleanBackground />
      <SEO 
        title="Settings - StarTrade AI"
        description="Manage your account settings"
      />
      
      <DashboardSidebar user={{...user, license_tier: licenseStatus?.license_tier}} />

      <div className={styles.settingsPage}>
        <div className={styles.container}>
          <motion.div 
            className={styles.header}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
          >
            <h1>Settings</h1>
            <p>Manage your account and preferences</p>
          </motion.div>

          <div className={styles.settingsGrid}>
            {/* Profile Settings */}
            <motion.div 
              className={styles.card}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.05 }}
            >
              <div className={styles.cardHeader}>
                <h2>Profile Information</h2>
              </div>

              <div className={styles.formGroup}>
                <label>
                  <FontAwesomeIcon icon={faUser} />
                  Full Name
                </label>
                <input
                  type="text"
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  placeholder="Enter your name"
                />
              </div>

              <div className={styles.formGroup}>
                <label>
                  <FontAwesomeIcon icon={faEnvelope} />
                  Email Address
                </label>
                <input
                  type="email"
                  value={formData.email}
                  onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                  placeholder="Enter your email"
                />
                {emailChanged && (
                  <small className={styles.emailNote}>
                    ⚠️ Please verify your new email address
                  </small>
                )}
              </div>

              {message.text && (
                <div className={`${styles.message} ${styles[message.type]}`}>
                  {message.text}
                </div>
              )}

              <button 
                className={styles.saveBtn}
                onClick={handleSave}
                disabled={isSaving}
              >
                <FontAwesomeIcon icon={faSave} />
                {isSaving ? 'Saving...' : 'Save Changes'}
              </button>
            </motion.div>

            {/* Change Password */}
            <motion.div 
              className={styles.card}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
            >
              <div className={styles.cardHeader}>
                <h2>Change Password</h2>
              </div>

              <div className={styles.formGroup}>
                <label>
                  <FontAwesomeIcon icon={faLock} />
                  Current Password
                </label>
                <input
                  type="password"
                  value={passwordData.currentPassword}
                  onChange={(e) => setPasswordData({ ...passwordData, currentPassword: e.target.value })}
                  placeholder="Enter current password"
                />
              </div>

              <div className={styles.formGroup}>
                <label>
                  <FontAwesomeIcon icon={faKey} />
                  New Password
                </label>
                <input
                  type="password"
                  value={passwordData.newPassword}
                  onChange={(e) => setPasswordData({ ...passwordData, newPassword: e.target.value })}
                  placeholder="Enter new password (min 8 characters)"
                />
              </div>

              <div className={styles.formGroup}>
                <label>
                  <FontAwesomeIcon icon={faKey} />
                  Confirm New Password
                </label>
                <input
                  type="password"
                  value={passwordData.confirmPassword}
                  onChange={(e) => setPasswordData({ ...passwordData, confirmPassword: e.target.value })}
                  placeholder="Confirm new password"
                />
              </div>

              {passwordMessage.text && (
                <div className={`${styles.message} ${styles[passwordMessage.type]}`}>
                  {passwordMessage.text}
                </div>
              )}

              <button 
                className={styles.saveBtn}
                onClick={handleChangePassword}
                disabled={isChangingPassword}
              >
                <FontAwesomeIcon icon={faKey} />
                {isChangingPassword ? 'Changing...' : 'Change Password'}
              </button>
            </motion.div>

            {/* Danger Zone */}
            <motion.div 
              className={`${styles.card} ${styles.dangerCard}`}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.15 }}
            >
              <div className={styles.cardHeader}>
                <h2>Danger Zone</h2>
              </div>

              <div className={styles.dangerContent}>
                <div>
                  <h3>Delete Account</h3>
                  <p>Once you delete your account, there is no going back. Please be certain.</p>
                </div>
                
                {!showDeleteConfirm ? (
                  <button 
                    className={styles.dangerBtn}
                    onClick={() => setShowDeleteConfirm(true)}
                  >
                    <FontAwesomeIcon icon={faTrash} />
                    Delete Account
                  </button>
                ) : (
                  <div className={styles.confirmDelete}>
                    <p>Are you sure? This action cannot be undone.</p>
                    <div className={styles.confirmButtons}>
                      <button onClick={() => setShowDeleteConfirm(false)}>Cancel</button>
                      <button 
                        className={styles.confirmBtn}
                        onClick={handleDeleteAccount}
                      >
                        Yes, Delete
                      </button>
                    </div>
                  </div>
                )}
              </div>
            </motion.div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DashboardSettings;

