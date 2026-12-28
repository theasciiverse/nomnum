//! Session log to stderr, off unless `LOG_LEVEL` is `info` or `debug`:
//! `LOG_LEVEL=debug nomnum 2>nomnum.log`. `info` has the screens, games and
//! what happens in them, `debug` adds every key and a snapshot a second.

pub fn enabled(debug: bool) -> bool {
    use std::sync::OnceLock;
    static LEVEL: OnceLock<u8> = OnceLock::new();
    let level = *LEVEL.get_or_init(|| match std::env::var("LOG_LEVEL").as_deref() {
        Ok("info") => 1,
        Ok("debug" | "trace") => 2,
        _ => 0,
    });
    level > u8::from(debug)
}

pub fn write(kind: &str, text: &str) {
    use std::io::Write;
    let now = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .unwrap_or_default();
    // A closed stderr must not stop the game.
    let _ = writeln!(
        std::io::stderr(),
        "{}.{:03} {kind} {text}",
        now.as_secs(),
        now.subsec_millis()
    );
}

macro_rules! info {
    ($kind:expr, $($arg:tt)*) => {
        if $crate::log::enabled(false) {
            $crate::log::write($kind, &format!($($arg)*));
        }
    };
}
macro_rules! debug {
    ($kind:expr, $($arg:tt)*) => {
        if $crate::log::enabled(true) {
            $crate::log::write($kind, &format!($($arg)*));
        }
    };
}
pub(crate) use {debug, info};
