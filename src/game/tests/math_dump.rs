//! Every kind of question the game asks, written out for a checker that
//! shares no code with it: `asciiverse/check-math.py`.

use super::*;

/// Boards of every mode, level 1 to 40 and three late ones, each cell with
/// its rule, whether the game takes it and what the game says about it; then
/// gate problems. Tab-separated lines.
/// `cargo test --release math_dump -- --ignored --nocapture | asciiverse/check-math.py`
#[test]
#[ignore = "prints a few hundred thousand lines for asciiverse/check-math.py"]
fn math_dump() {
    use std::io::Write;
    let mut out = std::io::BufWriter::new(std::io::stdout().lock());
    for mode in Mode::ALL {
        for level in (1..=40).chain([60, 80, 99]) {
            for seed in 0..40 {
                let g = Game::new(GameConfig {
                    mode,
                    start_level: level,
                    seed: seed * 1000 + u64::from(level),
                    grid_w: 6,
                    grid_h: 5,
                    tuning: T.clone(),
                    hints: true,
                    difficulty: Challenge::Normal,
                });
                for (_, s) in g.board.slots() {
                    let badged = s.cell.badge.is_some();
                    let says = if s.cell.correct {
                        rules::right_text(&s.rule, &s.value, badged).join("|")
                    } else {
                        rules::wrong_text(&s.rule, &s.value, badged)
                    };
                    writeln!(
                        out,
                        "\nCELL\t{}\t{level}\t{}\t{}\t{}\t{says}",
                        mode.name(),
                        s.rule.title(),
                        s.value.label(),
                        s.cell.correct,
                    )
                    .unwrap();
                }
            }
        }
    }
    let mut rng = StdRng::seed_from_u64(5);
    for _ in 0..5000 {
        for wrong in 0..5 {
            let p = nomnum_builders::gate_problem(
                wrong,
                T.gate_choices(wrong),
                &T.gates.ladder,
                &mut rng,
            );
            for c in &p.choices {
                let says = if *c == p.answer {
                    String::new()
                } else {
                    p.explain(*c)
                };
                let right = *c == p.answer;
                writeln!(out, "\nGATE\t{wrong}\t{}\t{c}\t{right}\t{says}", p.label()).unwrap();
            }
        }
    }
}
