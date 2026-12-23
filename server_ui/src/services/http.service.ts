import { Injectable, inject, isDevMode } from '@angular/core';
import { HttpClient, HttpErrorResponse, HttpHeaders, HttpParams, HttpResponse } from '@angular/common/http';
import { firstValueFrom, Observable } from 'rxjs';


export type QueryParams = Record<string, string | number | boolean | undefined | null>;

export interface RequestOptions {
  params?: QueryParams;
  headers?: Record<string, string>;
}

export interface ApiResponse<T> {
  status: number;
  data: T;
}

@Injectable({
    providedIn: 'root'
})
export class HttpService {

    private http = inject(HttpClient);
    private baseUrl = isDevMode() ? 'http://localhost:8000/api' : '/api';

    private cleanEndpoint(endpoint: string): string {
        const withSlash = endpoint.startsWith('/') ? endpoint : `/${endpoint}`;
        return withSlash.length > 1 ? withSlash.replace(/\/+$/, '') : withSlash;
    }

    private getFullPathEndpoint(endpoint: string) {
        return `${this.baseUrl}${this.cleanEndpoint(endpoint)}`;
    }

    private buildOptions(options?: RequestOptions): { params: HttpParams; headers?: HttpHeaders } {
        return {
            params: this.buildHttpParams(options?.params),
            ...(options?.headers && { headers: new HttpHeaders(options.headers) })
        };
    }

    private buildHttpParams(params?: QueryParams): HttpParams {
        let httpParams = new HttpParams();
        if (!params) return httpParams;

        Object.entries(params).forEach(([key, value]) => {
            if (value !== undefined && value !== null) {
                httpParams = httpParams.set(key, String(value));
            }
        });

        return httpParams;
    }

    private async executeRequest<T>(
        method: string,
        endpoint: string,
        requestFn: () => Observable<HttpResponse<T>>
    ): Promise<ApiResponse<T>> {
        try {
            const response = await firstValueFrom(requestFn());
            return {
                status: response.status,
                data: response.body as T,
            }
        } catch (err) {
            if (err instanceof HttpErrorResponse) {
                // 
            }
            console.error(`Ошибка ${method}-запроса на ${endpoint}:`, err);
            throw err;
        }
    }

    public async get<TResponse>(endpoint: string, params?: Record<string, string | number | boolean>): Promise<ApiResponse<TResponse>> {
        return this.executeRequest<TResponse>('GET', this.getFullPathEndpoint(endpoint), () => 
            this.http.get<TResponse>(this.getFullPathEndpoint(endpoint), { ...this.buildOptions(params), observe: 'response' })
        )
    }

    public post<TResponse, TBody = unknown>(
        endpoint: string,
        body?: TBody,
        options?: RequestOptions
    ): Promise<ApiResponse<TResponse>> {
        return this.executeRequest<TResponse>('POST', endpoint, () =>
            this.http.post<TResponse>(
                this.getFullPathEndpoint(endpoint),
                body ?? null,
                { ...this.buildOptions(options), observe: 'response' }
            )
        );
    }

    public patch<TResponse, TBody = unknown>(
        endpoint: string,
        body?: TBody,
        options?: RequestOptions
    ): Promise<ApiResponse<TResponse>> {
        return this.executeRequest<TResponse>('PATCH', endpoint, () =>
            this.http.patch<TResponse>(
                this.getFullPathEndpoint(endpoint),
                body ?? null,
                { ...this.buildOptions(options), observe: 'response' }
            )
        );
    }

    public delete<TResponse>(endpoint: string, options?: RequestOptions): Promise<ApiResponse<TResponse>> {
        return this.executeRequest<TResponse>('DELETE', endpoint, () =>
            this.http.delete<TResponse>(this.getFullPathEndpoint(endpoint), { ...this.buildOptions(options), observe: 'response' } )
        );
    }
}
