import { Component, inject, input } from "@angular/core";
import { SHARED_UI } from "../../app/shared-ui";
import { RouterOutlet, RouterLink, Router } from '@angular/router';
import { NzBreadCrumbModule } from 'ng-zorro-antd/breadcrumb';
import { NgTemplateOutlet } from '@angular/common';
import { NzPageHeaderModule } from "ng-zorro-antd/page-header";
import { NzSpaceModule } from "ng-zorro-antd/space";
import { NzButtonType } from "ng-zorro-antd/button";


export interface IAction {
    id: number;
    title: string;
    type?: NzButtonType;
    func: () => any;
}

@Component({
    selector: 'app-content-layout',
    templateUrl: './app-content-layout.component.html',
    styleUrl: './app-content-layout.component.scss',
    imports: [
        SHARED_UI,
        NgTemplateOutlet,
        NzBreadCrumbModule,
        NzPageHeaderModule,
        NzSpaceModule,
    ],
})
export class AppContentLayoutComponent {

    private router = inject(Router);
    public header = input<any>(null);
    public title = input.required<string>();
    public subTitle = input<string>();
    public body = input<any>(null);
    public backRoute = input<any[]>();
    public headerActions = input<IAction[]>();

    public isCollapsed = false;
    protected readonly date = new Date();

    public onBackHandler() {
        const backRoute = this.backRoute();
        if (backRoute) {
            this.router.navigate(backRoute);
        }
    }
}
