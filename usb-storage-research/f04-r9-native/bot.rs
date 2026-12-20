//! Restricted synthetic WRITE(10) BOT transport. Produces provisional CSW only.
use std::io::{self, Read, Write};
const SECTOR: usize = 512;
const MAX_PAYLOAD: usize = 16 * SECTOR;

#[derive(Debug)]
enum State {
    Idle,
    Out { tag: u32, length: usize, lba: u32, bytes: Vec<u8> },
    Failed { tag: u32, residue: u32 },
    Reset,
}

struct Bot {
    state: State,
    sectors: u32,
}

fn le(raw: &[u8]) -> u32 {
    u32::from_le_bytes(raw.try_into().expect("fixed field width"))
}

impl Bot {
    fn new(sectors: u32) -> Self {
        Self { state: State::Idle, sectors }
    }

    fn cbw(&mut self, data: &[u8]) -> Result<(), &'static str> {
        if !matches!(self.state, State::Idle) || data.len() != 31 ||
           &data[..4] != b"USBC" || data[12..15] != [0, 0, 10] ||
           data[25..].iter().any(|byte| *byte != 0) {
            self.state = State::Reset;
            return Err("invalid CBW");
        }
        let tag = le(&data[4..8]);
        let length = le(&data[8..12]);
        let lba = u32::from_be_bytes(data[17..21].try_into().unwrap());
        let count = u32::from(u16::from_be_bytes(data[22..24].try_into().unwrap()));
        self.state = if data[15] != 0x2a || data[16] != 0 || data[21] != 0 ||
            data[24] != 0 || !(1..=16).contains(&count) ||
            lba.checked_add(count).is_none_or(|end| end > self.sectors) ||
            length != count * SECTOR as u32 {
            State::Failed { tag, residue: length }
        } else {
            State::Out { tag, length: length as usize, lba, bytes: Vec::with_capacity(length as usize) }
        };
        Ok(())
    }

    fn out(&mut self, data: &[u8]) -> Result<(), &'static str> {
        if let State::Out { length, bytes, .. } = &mut self.state {
            if (1..=64).contains(&data.len()) && bytes.len() + data.len() <= *length {
                bytes.extend_from_slice(data);
                return Ok(());
            }
        }
        self.state = State::Reset;
        Err("invalid OUT")
    }

    fn csw(&mut self) -> Result<([u8; 13], Option<(u32, Vec<u8>)>), &'static str> {
        let (tag, residue, status, staged) = match std::mem::replace(&mut self.state, State::Reset) {
            State::Out { tag, length, lba, bytes } if bytes.len() == length => {
                self.state = State::Idle;
                (tag, 0, 0, Some((lba, bytes)))
            }
            State::Failed { tag, residue } => (tag, residue, 1, None),
            _ => return Err("incomplete command"),
        };
        let mut csw = [0; 13];
        csw[..4].copy_from_slice(b"USBS");
        csw[4..8].copy_from_slice(&tag.to_le_bytes());
        csw[8..12].copy_from_slice(&residue.to_le_bytes());
        csw[12] = status;
        Ok((csw, staged))
    }
}

fn invalid(message: &'static str) -> io::Error {
    io::Error::new(io::ErrorKind::InvalidData, message)
}

fn main() -> io::Result<()> {
    // Fixture-only harness. Frames are (opcode u8, size LE u16, body).
    let mut bot = Bot::new(67584);
    let mut input = io::stdin().lock();
    let mut output = io::stdout().lock();
    let mut received = 0;
    for _ in 0..512 {
        let mut op = [0; 1];
        if input.read(&mut op)? == 0 {
            return if matches!(bot.state, State::Idle) { Ok(()) } else { Err(invalid("unfinished transport")) };
        }
        let mut size = [0; 2];
        input.read_exact(&mut size)?;
        let size = u16::from_le_bytes(size) as usize;
        received += size;
        if size > 64 || received > 24576 {
            return Err(invalid("byte budget"));
        }
        let mut data = [0; 64];
        input.read_exact(&mut data[..size])?;
        match (op[0], size) {
            (1, _) => bot.cbw(&data[..size]).map_err(invalid)?,
            (2, _) => bot.out(&data[..size]).map_err(invalid)?,
            (3, 0) => {
                let (csw, staged) = bot.csw().map_err(invalid)?;
                let (lba, data) = staged.unwrap_or_default();
                if data.len() > MAX_PAYLOAD {
                    return Err(invalid("stage length"));
                }
                output.write_all(&csw)?;
                output.write_all(&lba.to_le_bytes())?;
                output.write_all(&(data.len() as u16).to_le_bytes())?;
                output.write_all(&data)?;
                // Caller may withdraw this provisional result on any error.
                if csw[12] != 0 {
                    return Ok(());
                }
            }
            (4, 0) => bot.state = State::Idle,
            _ => return Err(invalid("invalid frame")),
        }
    }
    if input.read(&mut [0; 1])? == 0 && matches!(bot.state, State::Idle) {
        Ok(())
    } else {
        Err(invalid("operation budget or unfinished transport"))
    }
}
