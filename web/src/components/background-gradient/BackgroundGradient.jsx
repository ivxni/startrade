import React from "react";
import { motion } from "motion/react";
import styles from "./BackgroundGradient.module.scss";

export const BackgroundGradient = ({ children, animate = true }) => {
    return (
        <div className={styles.wrapper}>
            <motion.div
                className={styles.gradient}
                animate={animate ? {
                    backgroundPosition: ["0% 50%", "100% 50%", "0% 50%"],
                } : {}}
                transition={animate ? {
                    duration: 5,
                    repeat: Infinity,
                    repeatType: "reverse",
                } : {}}
            />
            <motion.div
                className={styles.gradientBlur}
                animate={animate ? {
                    backgroundPosition: ["0% 50%", "100% 50%", "0% 50%"],
                } : {}}
                transition={animate ? {
                    duration: 5,
                    repeat: Infinity,
                    repeatType: "reverse",
                } : {}}
            />
            <div className={styles.content}>
                {children}
            </div>
        </div>
    );
};
