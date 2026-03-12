import styles from "./Input.module.scss";

const Input = ({ placeholder, type, value, onChange, required, label, id }) => {
    return (
        <div className={styles.Input}>
            <label htmlFor={id}>{label}</label>
            <input type={type} placeholder={placeholder} value={value} onChange={onChange} required={required} id={id} />
        </div>
    );
};

export default Input;