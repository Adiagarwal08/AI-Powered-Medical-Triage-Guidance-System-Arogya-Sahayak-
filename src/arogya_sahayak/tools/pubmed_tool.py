"""
PubMed API Tool - NCBI E-utilities
Free medical reference API - no API key required
"""
import time
import requests
from typing import List, Dict, Any, Optional
from urllib.parse import quote


class PubMedTool:
    """
    PubMed API tool using NCBI E-utilities
    Free, no API key required
    """
    
    BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
    SEARCH_URL = f"{BASE_URL}/esearch.fcgi"
    FETCH_URL = f"{BASE_URL}/efetch.fcgi"
    
    def __init__(self):
        self.last_request_time = 0
        self.min_request_interval = 0.34  # ~3 requests per second (NCBI rate limit)
    
    def _rate_limit(self):
        """Respect NCBI rate limit (3 requests per second)"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.min_request_interval:
            time.sleep(self.min_request_interval - time_since_last)
        self.last_request_time = time.time()
    
    def search(
        self,
        query: str,
        max_results: int = 5,
        sort: str = "relevance"
    ) -> List[Dict[str, Any]]:
        """
        Search PubMed for medical references
        
        Args:
            query: Search query (symptoms, condition, treatment, etc.)
            max_results: Maximum number of results to return (default: 5)
            sort: Sort order - "relevance" or "pub_date" (default: "relevance")
        
        Returns:
            List of dictionaries with article information including:
            - title: Article title
            - authors: List of authors
            - abstract: Article abstract
            - pub_date: Publication date
            - pmid: PubMed ID
            - doi: DOI if available
            - url: PubMed URL
        """
        self._rate_limit()
        
        try:
            # Step 1: Search for article IDs
            search_params = {
                "db": "pubmed",
                "term": query,
                "retmax": max_results,
                "retmode": "json",
                "sort": sort
            }
            
            response = requests.get(self.SEARCH_URL, params=search_params, timeout=10)
            
            if response.status_code != 200:
                return []
            
            data = response.json()
            id_list = data.get("esearchresult", {}).get("idlist", [])
            
            if not id_list:
                return []
            
            # Step 2: Fetch article details
            self._rate_limit()
            
            fetch_params = {
                "db": "pubmed",
                "id": ",".join(id_list),
                "retmode": "xml",
                "rettype": "abstract"
            }
            
            response = requests.get(self.FETCH_URL, params=fetch_params, timeout=10)
            
            if response.status_code != 200:
                return []
            
            # Parse XML response (simplified parsing)
            articles = self._parse_xml_response(response.text, id_list)
            
            return articles
            
        except Exception as e:
            print(f"Error searching PubMed: {e}")
            return []
    
    def _parse_xml_response(self, xml_text: str, id_list: List[str]) -> List[Dict[str, Any]]:
        """Parse PubMed XML response"""
        import xml.etree.ElementTree as ET
        
        articles = []
        
        try:
            root = ET.fromstring(xml_text)
            
            # Find all PubmedArticle elements
            for article_elem in root.findall(".//PubmedArticle"):
                article = {}
                
                # Get PubMed ID
                pmid_elem = article_elem.find(".//PMID")
                if pmid_elem is not None:
                    article["pmid"] = pmid_elem.text
                
                # Get title
                title_elem = article_elem.find(".//ArticleTitle")
                if title_elem is not None:
                    article["title"] = title_elem.text
                
                # Get abstract
                abstract_elem = article_elem.find(".//AbstractText")
                if abstract_elem is not None:
                    article["abstract"] = abstract_elem.text
                else:
                    article["abstract"] = "No abstract available"
                
                # Get authors
                authors = []
                for author_elem in article_elem.findall(".//Author"):
                    last_name = author_elem.find("LastName")
                    first_name = author_elem.find("ForeName")
                    if last_name is not None:
                        author_name = last_name.text
                        if first_name is not None:
                            author_name += f", {first_name.text}"
                        authors.append(author_name)
                article["authors"] = authors[:5]  # Limit to first 5 authors
                
                # Get publication date
                pub_date_elem = article_elem.find(".//PubDate")
                if pub_date_elem is not None:
                    year_elem = pub_date_elem.find("Year")
                    month_elem = pub_date_elem.find("Month")
                    if year_elem is not None:
                        date_str = year_elem.text
                        if month_elem is not None:
                            date_str = f"{month_elem.text} {date_str}"
                        article["pub_date"] = date_str
                    else:
                        article["pub_date"] = "Unknown"
                else:
                    article["pub_date"] = "Unknown"
                
                # Get DOI
                doi_elem = article_elem.find(".//ELocationID[@EIdType='doi']")
                if doi_elem is not None:
                    article["doi"] = doi_elem.text
                else:
                    article["doi"] = None
                
                # Create PubMed URL
                if article.get("pmid"):
                    article["url"] = f"https://pubmed.ncbi.nlm.nih.gov/{article['pmid']}"
                
                articles.append(article)
            
        except Exception as e:
            print(f"Error parsing PubMed XML: {e}")
            # Return basic info if parsing fails
            for pmid in id_list:
                articles.append({
                    "pmid": pmid,
                    "title": "Article retrieved from PubMed",
                    "abstract": "Unable to parse full article details",
                    "authors": [],
                    "pub_date": "Unknown",
                    "doi": None,
                    "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}"
                })
        
        return articles
    
    def search_summaries(
        self,
        query: str,
        max_results: int = 5
    ) -> str:
        """
        Search PubMed and return formatted summaries
        
        Args:
            query: Search query
            max_results: Maximum number of results
        
        Returns:
            Formatted string with article summaries
        """
        articles = self.search(query, max_results=max_results)
        
        if not articles:
            return "No relevant medical references found in PubMed."
        
        summary = f"Found {len(articles)} relevant medical reference(s) from PubMed:\n\n"
        
        for i, article in enumerate(articles, 1):
            summary += f"**Reference {i}:**\n"
            summary += f"- **Title:** {article.get('title', 'N/A')}\n"
            
            if article.get('authors'):
                summary += f"- **Authors:** {', '.join(article['authors'][:3])}\n"
            
            if article.get('pub_date'):
                summary += f"- **Published:** {article['pub_date']}\n"
            
            abstract = article.get('abstract', '')
            if abstract and len(abstract) > 300:
                abstract = abstract[:300] + "..."
            summary += f"- **Abstract:** {abstract}\n"
            
            if article.get('url'):
                summary += f"- **Link:** {article['url']}\n"
            
            summary += "\n"
        
        return summary


