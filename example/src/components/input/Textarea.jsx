import styles from "./Textarea.module.scss";

const Textarea = ({ placeholder, value, onChange, required, label, id, rows, maxLength }) => {
    return (
        <div className={styles.Textarea}>
            <label htmlFor={id}>{label}</label>
            <textarea 
                placeholder={placeholder} 
                value={value} 
                onChange={onChange} 
                required={required} 
                id={id} 
                rows={rows}
                maxLength={maxLength}
            />
        </div>
    );
};

export default Textarea;