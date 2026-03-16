import socket
import threading
import re

# --- ANSI Colors ---
RESET = "\033[0m"
BOLD = "\033[1m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
CYAN = "\033[36m"
WHITE = "\033[37m"
MAGENTA = "\033[35m"
CLEAR_SCREEN = "\033[2J\033[H"

WIDTH = 80

# --- Helper Functions ---

def len_visible(text):
    """Calculates length of string without ANSI escape codes."""
    return len(re.sub(r'\033\[[0-9;]*m', '', text))

def draw_line(content, color=RESET, align="left"):
    """Draws a single line with side borders, handling ANSI colors correctly."""
    vis_len = len_visible(content)
    inner_width = WIDTH - 2 # Space between borders
    
    if align == "left":
        # Add 1 space padding left
        padding = inner_width - vis_len - 1
        return f"{GREEN}│{RESET}{color} {content}{' ' * padding}{RESET}{GREEN}│{RESET}"
    elif align == "center":
        padding = inner_width - vis_len
        left_pad = padding // 2
        right_pad = padding - left_pad
        return f"{GREEN}│{RESET}{color}{' ' * left_pad}{content}{' ' * right_pad}{RESET}{GREEN}│{RESET}"
    return ""

def get_header(title):
    border = f"{GREEN}┌{'─' * (WIDTH - 2)}┐{RESET}"
    title_line = draw_line(f"{WHITE}{BOLD}HALKOTAUBERT - {title.upper()}{RESET}")
    divider = f"{GREEN}├{'─' * (WIDTH - 2)}┤{RESET}"
    nav_text = f"{CYAN}1) Etusivu  2) About Us  3) Tuotteet  4) Ostoskori  5) Kassalle  0) Lopeta{RESET}"
    nav_line = draw_line(nav_text)
    return f"{CLEAR_SCREEN}{border}\n{title_line}\n{divider}\n{nav_line}\n{divider}"

def get_footer(prompt_override=None):
    divider = f"{GREEN}├{'─' * (WIDTH - 2)}┤{RESET}"
    footer_text = "(c) 2026 Halkotaubert Oy | Fiskars-sertifioitu | Telnet-verkkokauppa v1.1"
    footer_line = draw_line(footer_text, color=WHITE, align="center")
    bottom = f"{GREEN}└{'─' * (WIDTH - 2)}┘{RESET}"
    prompt = prompt_override if prompt_override else f"{MAGENTA}Valitse toiminto (0-5): {RESET}"
    return f"{divider}\n{footer_line}\n{bottom}\n\n{prompt}"

# --- Products Data ---
PRODUCTS = [
    {"key": "A", "id": 1, "name": "Koivuhalko", "price": 95, "desc": "Ensiluokkaista koivua. Palaa puhtaasti ja antaa parhaan lämmön."},
    {"key": "B", "id": 2, "name": "Sekahalko", "price": 75, "desc": "Sekoitus eri lehtipuita. Luotettava ja edullinen valinta."},
    {"key": "C", "id": 3, "name": "Mäntyhalko", "price": 60, "desc": "Nopeasti syttyvä mänty. Erinomainen saunan lämmitykseen."}
]

# --- Content Pages ---

def get_home_page():
    lines = [
        "",
        "Tervetuloa halkosivuille! Täältä löydät parhaat, ",
        "itse käsin hakatut koivuklapit suoraan metsästä.",
        "",
        "Me emme usko koneiden surinaan tai dieselin katkuun. ",
        "Vain liha, veri ja hiiliteräs tekevät halkoja, jotka ",
        "lämmittävät kodin ja sielun.",
        "",
        f"{YELLOW}       _     _     _       {RESET}",
        f"{YELLOW}      / \   / \   / \      {RESET}",
        f"{YELLOW}     /   \ /   \ /   \     {RESET}",
        f"{YELLOW}    |     |     |     |    {RESET} --- KÄSIN HAKATUT ---",
        f"{YELLOW}     \___/ \___/ \___/     {RESET}",
        ""
    ]
    page = get_header("Etusivu") + "\n"
    for line in lines:
        page += draw_line(line) + "\n"
    return page + get_footer()

def get_about_page():
    lines = [
        "",
        "Halkotaubert on perinteitä kunnioittava yhden miehen ",
        "klapitehdas. Uskomme, että koneella hakattu halko ",
        "menettää sielunsa. ",
        "",
        "Meillä jokainen isku on annettu rakkaudella ja ",
        "alkuperäisellä Fiskarsin kirveellä. Pölkyt ovat ",
        "tarkoin valittua suomalaista puuta.",
        ""
    ]
    page = get_header("About Us") + "\n"
    for line in lines:
        page += draw_line(line) + "\n"
    return page + get_footer()

def get_products_page():
    lines = ["Meidän laadukas valikoimamme:", ""]
    for p in PRODUCTS:
        lines.append(f"{BOLD}{p['key']}) {p['name']}{RESET} - {p['price']}€/m³")
        lines.append(f"   {p['desc']}")
        lines.append("")
    lines.append(f"{CYAN}Lisää tuote ostoskoriin valitsemalla KIRJAIN (A-C).{RESET}")
    
    page = get_header("Tuotteet") + "\n"
    for line in lines:
        page += draw_line(line) + "\n"
    return page + get_footer()

def get_cart_page(cart):
    lines = [""]
    if not cart:
        lines.append("Ostoskorisi on tyhjä.")
        lines.append("")
        lines.append("Mene tuotesivulle (3) ja lisää halkoja!")
    else:
        lines.append("Ostoskorisi sisältö:")
        lines.append("")
        total = 0
        for pid, qty in cart.items():
            product = PRODUCTS[pid-1]
            subtotal = product['price'] * qty
            total += subtotal
            lines.append(f"- {product['name']}: {qty} m³ x {product['price']}€ = {subtotal}€")
        lines.append("")
        lines.append(f"{BOLD}YHTEENSÄ: {total}€{RESET}")
        lines.append("")
        lines.append("Voit lisätä lisää tuotteita (3) tai siirtyä kassalle (5).")
    
    page = get_header("Ostoskori") + "\n"
    for line in lines:
        page += draw_line(line) + "\n"
    return page + get_footer()

def get_checkout_page(cart):
    if not cart:
        return get_cart_page(cart)
    
    lines = ["Olet tilaamassa seuraavat tuotteet:", ""]
    total = 0
    for pid, qty in cart.items():
        product = PRODUCTS[pid-1]
        subtotal = product['price'] * qty
        total += subtotal
        lines.append(f"- {product['name']}: {qty} m³ ({subtotal}€)")
    
    lines.append("")
    lines.append(f"{BOLD}LOPPUSUMMA: {total}€{RESET}")
    lines.append("")
    lines.append("Vahvista tilaus kirjoittamalla 'KYLLA'.")
    lines.append("Peruuta painamalla 1 (Etusivu).")
    
    page = get_header("Kassa") + "\n"
    for line in lines:
        page += draw_line(line) + "\n"
    return page + get_footer(prompt_override=f"{MAGENTA}Vahvista tilaus: {RESET}")

# --- Logic ---

def send_page(client_socket, content):
    content = content.replace("\n", "\r\n")
    client_socket.send(content.encode('utf-8'))

def handle_client(client_socket, address):
    print(f"[+] Connection from {address[0]}:{address[1]}")
    cart = {} # {product_id: quantity}
    try:
        current_page = "home"
        while True:
            if current_page == "home":
                send_page(client_socket, get_home_page())
            elif current_page == "about":
                send_page(client_socket, get_about_page())
            elif current_page == "products":
                send_page(client_socket, get_products_page())
            elif current_page == "cart":
                send_page(client_socket, get_cart_page(cart))
            elif current_page == "checkout":
                send_page(client_socket, get_checkout_page(cart))
            
            # Receive input
            raw_data = client_socket.recv(1024)
            if not raw_data:
                break
            data = raw_data.decode('utf-8', errors='ignore').strip().upper()
                
            if data == "1":
                current_page = "home"
            elif data == "2":
                current_page = "about"
            elif data == "3":
                current_page = "products"
            elif data == "4":
                current_page = "cart"
            elif data == "5":
                current_page = "checkout"
            elif data == "0":
                send_page(client_socket, f"\r\n{YELLOW}Kiitos käynnistä! Heippa.{RESET}\r\n")
                break
            elif current_page == "products" and data in ["A", "B", "C"]:
                # Map A->1, B->2, C->3
                pid = ord(data) - ord('A') + 1
                cart[pid] = cart.get(pid, 0) + 1
                product = PRODUCTS[pid-1]
                msg = draw_line(f"{GREEN}Lisätty 1m³ tuotetta {product['name']}!{RESET}")
                send_page(client_socket, "\n" + msg + "\n" + draw_line("(Paina jotain näppäintä jatkaaksesi)") + "\n")
                client_socket.recv(1024)
                continue
            elif current_page == "checkout" and data == "KYLLA":
                # Simulated Order Process
                print(f"[ORDER] New order from {address}: {cart}")
                
                total = 0
                item_lines = []
                for pid, qty in cart.items():
                    p = PRODUCTS[pid-1]
                    subtotal = p['price'] * qty
                    total += subtotal
                    item_lines.append(f"  - {p['name']} x {qty} ({p['price']}€/m³) = {subtotal}€")
                
                vat_rate = 0.255
                # VAT share of the total price (assuming price is VAT inclusive)
                vat_amount = total * (vat_rate / (1 + vat_rate))
                net_price = total - vat_amount
                
                success_msg = [
                    "",
                    f"{GREEN}TILAUKSESI ON VASTAANOTETTU!{RESET}",
                    "",
                    "Kiitos tilauksesta. Tässä kuittisi:",
                    "------------------------------------------"
                ]
                success_msg.extend(item_lines)
                success_msg.extend([
                    "------------------------------------------",
                    f"Veroton hinta: {net_price:.2f}€",
                    f"ALV osuus (25.5%): {vat_amount:.2f}€",
                    f"{BOLD}YHTEENSÄ (sis. ALV): {total:.2f}€{RESET}",
                    "------------------------------------------",
                    "",
                    "Halkosi hakataan pian.",
                    "",
                    "Paina jotain näppäintä palataksesi etusivulle.",
                    ""
                ])
                page = get_header("Tilaus Vahvistettu") + "\n"
                for l in success_msg:
                    page += draw_line(l) + "\n"
                send_page(client_socket, page + get_footer())
                client_socket.recv(1024)
                cart = {} 
                current_page = "home"
                continue
                
    except Exception as e:
        print(f"[-] Error handling client: {e}")
    finally:
        client_socket.close()
        print(f"[-] Connection closed with {address[0]}:{address[1]}")

def main():
    host = "0.0.0.0"
    port = 2323
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((host, port))
    server.listen(5)
    print(f"[*] Telnet 'E-Commerce' listening on {host}:{port} (Fixed Layout)...")
    try:
        while True:
            client, addr = server.accept()
            client_handler = threading.Thread(target=handle_client, args=(client, addr))
            client_handler.daemon = True
            client_handler.start()
    except KeyboardInterrupt:
        print("\n[*] Server shutting down.")
    finally:
        server.close()

if __name__ == "__main__":
    main()
