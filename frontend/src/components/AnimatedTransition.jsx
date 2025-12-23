import { motion } from "framer-motion";
import PropTypes from "prop-types";

export default function AnimatedTransition({
    children,
    delay = 0,
    className = "",
}) {
    return (
        <motion.div
            className={className}
            initial={{ opacity: 0, y: 50 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay, ease: "easeOut" }}
        >
            {children}
        </motion.div>
    );
}

AnimatedTransition.propTypes = {
    children: PropTypes.node.isRequired,
    delay: PropTypes.number,
    className: PropTypes.string,
};
