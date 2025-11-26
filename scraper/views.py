import requests
from bs4 import BeautifulSoup
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.core.mail import EmailMessage
from django.conf import settings
from django.contrib import messages

@login_required(login_url='/login/')
def scraping_view(request):
    query = request.GET.get('q')
    results = None
    
    if query:
        encoded_query = requests.utils.quote(query)
        url = f"https://es.wikipedia.org/w/index.php?go=Buscar&search={encoded_query}" 
        
        # IMPORTANTE: Definimos un User-Agent para que Wikipedia no nos bloquee
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

        try:
            # Pasamos los headers en la petición
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status() 
            
            soup = BeautifulSoup(response.content, 'html.parser')
            results = []
            
            # --- LÓGICA DE EXTRACCIÓN ---

            # 1. INTENTAR EXTRAER LA LISTA DE RESULTADOS
            search_results_div = soup.find('ul', class_='mw-search-results')
            
            if search_results_div:
                for li in search_results_div.find_all('li', class_='mw-search-result'):
                    link = li.find('a')
                    snippet = li.find('div', class_='searchresult')
                    
                    if link and snippet:
                        results.append({
                            'titulo': link.get_text(),
                            'url': link.get('href'),
                            'snippet': snippet.get_text()
                        })

            # 2. VERIFICAR SI HUBO REDIRECCIÓN AL ARTÍCULO ÚNICO
            else:
                 title_tag = soup.find('h1', id='firstHeading')
                 
                 if title_tag:
                    content_div = soup.find('div', class_='mw-parser-output')
                    first_paragraph_text = None
                    
                    if content_div:
                        # Buscamos párrafos directos para evitar tablas o índices
                        paragraphs = content_div.find_all('p', recursive=False)
                        # Si no hay directos, buscamos en profundidad (fallback)
                        if not paragraphs:
                             paragraphs = content_div.find_all('p')

                        for p in paragraphs: 
                            if p.get_text(strip=True):
                                first_paragraph_text = p.get_text()
                                break
                    
                    if first_paragraph_text:
                        results.append({
                            'titulo': title_tag.get_text(),
                            'url': response.url,
                            'snippet': first_paragraph_text
                        })
                    else:
                        messages.info(request, "Artículo encontrado, pero no se pudo extraer el texto principal.")
                 elif soup.find('p', class_='mw-search-nonefound'):
                     messages.warning(request, "No se encontraron artículos para la búsqueda.")

            # 3. ENVIAR CORREO SI HAY RESULTADOS
            if results:
                cuerpo = f"Resultados de scraping para '{query}':\n\n"
                for i, res in enumerate(results):
                    cuerpo += f"{i+1}. Título: {res['titulo']}\n"
                    cuerpo += f"   Snippet: {res['snippet'][:100]}...\n"
                    # Aseguramos que el enlace sea absoluto
                    link_url = res['url']
                    if link_url.startswith('/'):
                        link_url = f"https://es.wikipedia.org{link_url}"
                    cuerpo += f"   Link: {link_url}\n\n" 

                asunto = f"[Scraping] Resultados para '{query}'"
                
                email = EmailMessage(
                    subject=asunto,
                    body=cuerpo,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[request.user.email] 
                )
                email.send(fail_silently=False)
                messages.success(request, f"Resultados enviados a {request.user.email}.")
            else:
                # Solo mostrar error si no hubo otros mensajes informativos
                if not list(messages.get_messages(request)):
                     messages.error(request, f"No se pudo extraer contenido para '{query}'.")

        except Exception as e:
            messages.error(request, f"Error en el scraping: {e}")

    return render(request, 'scraper/search.html', {
        'query': query,
        'results': results,
    })